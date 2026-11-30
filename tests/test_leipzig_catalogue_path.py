from pathlib import Path
import ast


def test_leipzig_catalogue_index_uses_current_hub_data_file_layout():
    root = Path(__file__).resolve().parents[1]
    source = (root / "scripts/acquire_leipzig_balanced.py").read_text(encoding="utf-8")
    tree = ast.parse(source)
    index_path = next(
        node.value.value
        for node in tree.body
        if isinstance(node, ast.Assign)
        and any(isinstance(target, ast.Name) and target.id == "INDEX_PATH" for target in node.targets)
        and isinstance(node.value, ast.Constant)
    )
    assert index_path == "data/links.parquet"
