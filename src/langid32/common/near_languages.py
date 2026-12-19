"""Groups of languages easily taken for one another, and their sizes (config/near-languages.toml).

    python -m langid32.common.near_languages [--candidates selection-manifest.json]

prints the sizes, and whether a past selection had enough candidates for them.
"""
from __future__ import annotations

import argparse
import json
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
DEFAULT = ROOT / "config" / "near-languages.toml"
MEMBER_KEYS = {"sentences", "every_epoch", "tested"}


def load_groups(path: Path | str | None = None) -> dict[str, dict]:
    """{group: {"about", "ours": {code: size}, "outside": {code: {"sentences", "every_epoch", "tested"}}}}."""
    path = Path(path or DEFAULT)
    if not path.is_absolute() and not path.exists():
        path = ROOT / path
    groups = tomllib.loads(path.read_text(encoding="utf-8"))["group"]
    seen: dict[str, str] = {}
    for name, group in groups.items():
        if unknown := set(group) - {"about", "ours", "outside"}:
            raise ValueError(f"near-languages: {name} has unknown settings {sorted(unknown)}")
        members = {}
        for code, value in group.setdefault("outside", {}).items():
            value = value if isinstance(value, dict) else {"sentences": value}
            if unknown := set(value) - MEMBER_KEYS:
                raise ValueError(f"near-languages: {code} has unknown settings {sorted(unknown)}")
            members[code] = {"every_epoch": False, "tested": None, **value}
        group["outside"] = members
        sizes = {**group.setdefault("ours", {}), **{c: m.get("sentences") for c, m in members.items()}}
        for code, size in sizes.items():
            if code in seen:
                raise ValueError(f"near-languages: {code} is in two groups, {seen[code]} and {name}")
            seen[code] = name
            if type(size) is not int or size <= 0:
                raise ValueError(f"near-languages: {code} needs a positive number of sentences")
        for code, member in members.items():
            if member["tested"] is not None and (type(member["tested"]) is not int or member["tested"] <= 0):
                raise ValueError(f"near-languages: {code}: tested must be a positive number")
            if type(member["every_epoch"]) is not bool:
                raise ValueError(f"near-languages: {code}: every_epoch must be true or false")
    return groups


def ours(groups: dict) -> dict[str, int]:
    return {code: size for group in groups.values() for code, size in group["ours"].items()}


def outside(groups: dict) -> dict[str, dict]:
    return {code: member for group in groups.values() for code, member in group["outside"].items()}


def extra_rows(groups: dict, base: int) -> dict[str, int]:
    """Sentences of our languages beyond the size every language of the profile gets."""
    small = {code: size for code, size in ours(groups).items() if size < base}
    if small:
        raise ValueError(f"near-languages: sizes under the profile's {base}: {small}")
    return {code: size - base for code, size in ours(groups).items() if size > base}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--groups", type=Path)
    parser.add_argument("--candidates", type=Path, help="selection-manifest.json of an earlier selection")
    args = parser.parse_args()
    found = {}
    if args.candidates:
        manifest = json.loads(args.candidates.read_text(encoding="utf-8"))
        found = {code: entry["candidate_rows"] for code, entry in manifest["languages"].items()}
    for name, group in load_groups(args.groups).items():
        print(f"\n{name}: {group['about']}")
        for code, size in group["ours"].items():
            stock = f"  {found[code]:>8,} candidates{'' if found[code] >= size else '  NOT ENOUGH'}" if code in found else ""
            print(f"  {code:<9}{size:>8,}  ours   {stock}")
        for code, member in group["outside"].items():
            notes = ["every epoch"] if member["every_epoch"] else []
            if member["tested"]:
                notes.append(f"at most {member['tested']:,} tested")
            print(f"  {code:<9}{member['sentences']:>8,}  other    {', '.join(notes)}")


if __name__ == "__main__":
    main()
