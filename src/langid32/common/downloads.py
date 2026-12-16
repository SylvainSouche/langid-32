"""Model files are downloaded on GitHub runners only.

Elsewhere a model must already be there: a script started from another folder must not fetch
gigabytes by itself. Set LANGID32_ALLOW_MODEL_DOWNLOAD=1 to allow it on your own machine.
"""
from __future__ import annotations

import hashlib
import os
from pathlib import Path


class ModelDownloadRefused(RuntimeError):
    pass


def allowed() -> bool:
    return os.environ.get("GITHUB_ACTIONS") == "true" or os.environ.get("LANGID32_ALLOW_MODEL_DOWNLOAD") == "1"


def require_allowed(what: str) -> None:
    if not allowed():
        raise ModelDownloadRefused(f"{what} is not on this machine, and models are downloaded on GitHub only. Run the "
                                   "Benchmark workflow, or set LANGID32_ALLOW_MODEL_DOWNLOAD=1.")


def hub_file(repo: str, filename: str, revision: str | None = None) -> str:
    """A model file of the Hugging Face Hub: from the local cache, or downloaded where that is allowed."""
    from huggingface_hub import hf_hub_download
    from huggingface_hub.errors import LocalEntryNotFoundError
    try:
        return hf_hub_download(repo, filename, revision=revision, local_files_only=not allowed())
    except LocalEntryNotFoundError:
        require_allowed(f"{repo}/{filename}")
        raise


def url_file(url: str, path: Path, sha256: str | None = None) -> Path:
    """A model file from a web address. A download that stops, or another file, is never kept as the model."""
    if path.is_file():
        return path
    require_allowed(path.name)
    import urllib.request
    path.parent.mkdir(parents=True, exist_ok=True)
    part = path.with_name(path.name + ".part")
    _, headers = urllib.request.urlretrieve(url, part)
    expected = headers.get("Content-Length")
    if expected and part.stat().st_size != int(expected):
        raise OSError(f"{path.name}: the download stopped at {part.stat().st_size:,} of {int(expected):,} bytes")
    if sha256:
        with part.open("rb") as stream:
            if hashlib.file_digest(stream, "sha256").hexdigest() != sha256:
                raise OSError(f"{path.name}: the file differs from the registered sha256")
    part.replace(path)
    return path
