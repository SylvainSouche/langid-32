"""Three comparable language-ID model families; class count is configurable."""
from __future__ import annotations

import torch
from torch import nn
from torch.nn import functional as F


class SparseNgramLogReg(nn.Module):
    """A1: hashed character n-gram counts followed by a linear classifier."""
    def __init__(self, buckets: int = 65536, classes: int = 34):
        super().__init__()
        self.weight = nn.Parameter(torch.empty(classes, buckets))
        self.bias = nn.Parameter(torch.zeros(classes))
        nn.init.xavier_uniform_(self.weight)

    def forward(self, features: torch.Tensor) -> torch.Tensor:
        if features.layout == torch.sparse_coo:
            return torch.sparse.mm(features, self.weight.t()) + self.bias
        return F.linear(features, self.weight, self.bias)


class CharEmbeddingBag(nn.Module):
    """A2: pooled hashed character n-gram embeddings + head.

    hidden > 0 puts ReLU layers of that width (with dropout) between the pooled embedding and the
    head, so n-gram evidence can interact; hidden_layers sets how many; hidden = 0 is the plain
    linear head. pooling "mean" averages the n-gram embeddings; "mean_max" concatenates the mean
    and the per-dimension max, so a language seen in few n-grams (one of five in a mix) still stands
    out. Both read one embedding table, so the size in bytes barely changes.
    """
    def __init__(self, buckets: int = 32768, dimension: int = 32,
                 classes: int = 34, hidden: int = 0, dropout: float = 0.1,
                 hidden_layers: int = 1, pooling: str = "mean"):
        super().__init__()
        if pooling not in ("mean", "mean_max"):
            raise ValueError(f"pooling must be mean or mean_max, not {pooling!r}")
        if hidden_layers < 1:
            raise ValueError("hidden_layers must be at least 1")
        self.pooling = pooling
        self.embedding = nn.EmbeddingBag(buckets, dimension, mode="mean")
        pooled = dimension * (2 if pooling == "mean_max" else 1)
        layers, width = [], pooled
        for _ in range(hidden_layers if hidden > 0 else 0):
            layers += [nn.Linear(width, hidden), nn.ReLU(), nn.Dropout(dropout)]
            width = hidden
        self.hidden = nn.Sequential(*layers) if layers else nn.Identity()
        self.classifier = nn.Linear(width, classes)

    def forward(self, token_ids: torch.Tensor,
                offsets: torch.Tensor) -> torch.Tensor:
        pooled = self.embedding(token_ids, offsets)
        if self.pooling == "mean_max":
            peak = nn.functional.embedding_bag(token_ids, self.embedding.weight, offsets, mode="max")
            pooled = torch.cat([pooled, peak], dim=1)
        return self.classifier(self.hidden(pooled))


class TransformerBlock(nn.Module):
    def __init__(self, dimension: int = 128, heads: int = 4,
                 ff_dimension: int = 384, dropout: float = 0.1):
        super().__init__()
        self.norm1 = nn.LayerNorm(dimension)
        self.attention = nn.MultiheadAttention(
            dimension, heads, dropout=dropout, batch_first=True
        )
        self.norm2 = nn.LayerNorm(dimension)
        self.ff = nn.Sequential(
            nn.Linear(dimension, ff_dimension),
            nn.GELU(),
            nn.Linear(ff_dimension, dimension),
        )
        self.dropout = nn.Dropout(dropout)

    def forward(self, x: torch.Tensor, padding_mask: torch.Tensor) -> torch.Tensor:
        normalized = self.norm1(x)
        attended, _ = self.attention(
            normalized, normalized, normalized,
            key_padding_mask=padding_mask, need_weights=False
        )
        x = x + self.dropout(attended)
        return x + self.dropout(self.ff(self.norm2(x)))


class ByteTransformer(nn.Module):
    """B: compact bidirectional byte Transformer with a CLS classifier."""
    def __init__(self, max_bytes: int = 256, dimension: int = 128,
                 layers: int = 4, heads: int = 4, ff_dimension: int = 384,
                 classes: int = 34, dropout: float = 0.1):
        super().__init__()
        self.max_bytes = max_bytes
        self.byte_embedding = nn.Embedding(259, dimension, padding_idx=0)
        self.position_embedding = nn.Embedding(max_bytes + 1, dimension)
        self.blocks = nn.ModuleList([
            TransformerBlock(dimension, heads, ff_dimension, dropout)
            for _ in range(layers)
        ])
        self.final_norm = nn.LayerNorm(dimension)
        self.classifier = nn.Linear(dimension, classes)

    def forward(self, input_ids: torch.Tensor) -> torch.Tensor:
        return self.classifier(self.sentence_vector(input_ids))

    def sentence_vector(self, input_ids: torch.Tensor) -> torch.Tensor:
        x, _, _ = self.encode_bytes(input_ids)
        return self.final_norm(x[:, 0])

    def encode_bytes(self, input_ids: torch.Tensor, taps: tuple[int, ...] = ()):
        """Byte states after the last block, the states at `taps` (0 = embeddings, k = after
        block k), and the padding mask."""
        _, length = input_ids.shape
        if length > self.max_bytes + 1:
            raise ValueError("sequence exceeds configured max_bytes")
        positions = torch.arange(length, device=input_ids.device).unsqueeze(0)
        x = self.byte_embedding(input_ids) + self.position_embedding(positions)
        padding_mask = input_ids.eq(0)
        tapped = [x] if 0 in taps else []
        for k, block in enumerate(self.blocks, start=1):
            x = block(x, padding_mask)
            if k in taps:
                tapped.append(x)
        return x, tapped, padding_mask


class ClusterBranch(nn.Module):
    """Small Transformer stack that separates the members of language clusters.

    It reads the trunk's byte states at one or more layers (concatenated, then projected back
    to the trunk width), runs its own blocks and outputs one lean per cluster member.
    """
    def __init__(self, taps: int, dimension: int, heads: int, ff_dimension: int, layers: int,
                 outputs: int, dropout: float = 0.1):
        super().__init__()
        self.project = nn.Linear(taps * dimension, dimension)
        self.blocks = nn.ModuleList([TransformerBlock(dimension, heads, ff_dimension, dropout)
                                     for _ in range(layers)])
        self.norm = nn.LayerNorm(dimension)
        self.head = nn.Linear(dimension, outputs)

    def forward(self, states: list[torch.Tensor], padding_mask: torch.Tensor) -> torch.Tensor:
        x = self.project(torch.cat(states, dim=-1))
        for block in self.blocks:
            x = block(x, padding_mask)
        return self.head(self.norm(x[:, 0]))


class BranchedByteTransformer(ByteTransformer):
    """B with a cluster branch: the trunk's head gives every output except the cluster members'
    leans, which come from the branch (see ClusterBranch). Same outputs as the plain model."""
    def __init__(self, max_bytes: int = 256, dimension: int = 128, layers: int = 4, heads: int = 4,
                 ff_dimension: int = 384, classes: int = 34, dropout: float = 0.1,
                 branch_taps: tuple[int, ...] = (), branch_layers: int = 1,
                 lean_columns: tuple[int, ...] = ()):
        super().__init__(max_bytes, dimension, layers, heads, ff_dimension, classes, dropout)
        if not branch_taps or not lean_columns:
            raise ValueError("a cluster branch needs tapped layers and lean columns")
        if any(t < 0 or t > layers for t in branch_taps):
            raise ValueError(f"branch taps must be between 0 and {layers}")
        self.branch_taps = tuple(sorted(set(int(t) for t in branch_taps)))
        self.lean_columns = list(lean_columns)
        self.branch = ClusterBranch(len(self.branch_taps), dimension, heads, ff_dimension,
                                    branch_layers, len(self.lean_columns), dropout)

    def forward(self, input_ids: torch.Tensor) -> torch.Tensor:
        x, tapped, padding_mask = self.encode_bytes(input_ids, self.branch_taps)
        logits = self.classifier(self.final_norm(x[:, 0]))
        leans = self.branch(tapped, padding_mask)
        index = torch.tensor(self.lean_columns, device=logits.device)
        return logits.index_copy(1, index, leans.to(logits.dtype))


class WordByteTransformer(ByteTransformer):
    """B1: the byte Transformer plus a small hashed word table.

    Each sentence's word and word-pair features (features.word_feature_ids) are looked up
    in a table of word_buckets x word_dimension and averaged; that vector joins the
    Transformer's sentence vector before the classifier. In training, word_dropout of the
    features are dropped at random, so the byte path keeps learning unseen words and names.
    """
    def __init__(self, max_bytes: int = 256, dimension: int = 128, layers: int = 4,
                 heads: int = 4, ff_dimension: int = 384, classes: int = 34, dropout: float = 0.1,
                 word_buckets: int = 65536, word_dimension: int = 16, word_dropout: float = 0.2):
        super().__init__(max_bytes, dimension, layers, heads, ff_dimension, classes, dropout)
        self.word_dropout = word_dropout
        self.words = nn.EmbeddingBag(word_buckets, word_dimension, mode="sum")
        self.classifier = nn.Linear(dimension + word_dimension, classes)

    def forward(self, input_ids: torch.Tensor, word_ids: torch.Tensor,
                word_offsets: torch.Tensor) -> torch.Tensor:
        bags = torch.zeros(len(word_ids), dtype=torch.long, device=word_ids.device)
        bags[word_offsets[1:]] = 1
        bags = bags.cumsum(0)                                   # which sentence each feature is in
        keep = torch.ones(len(word_ids), device=word_ids.device)
        if self.training and self.word_dropout > 0:
            keep = (torch.rand(len(word_ids), device=word_ids.device) >= self.word_dropout).float()
        kept = torch.zeros(len(word_offsets), device=word_ids.device).index_add_(0, bags, keep)
        weights = keep / kept.clamp(min=1)[bags]                # mean of the kept features
        words = self.words(word_ids, word_offsets, per_sample_weights=weights)
        return self.classifier(torch.cat([self.sentence_vector(input_ids), words], dim=1))


def parameter_count(model: nn.Module) -> int:
    return sum(parameter.numel() for parameter in model.parameters()
               if parameter.requires_grad)
