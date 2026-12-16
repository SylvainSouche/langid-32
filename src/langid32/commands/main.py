"""langid32: build a dataset, publish it, download it, train models. Guide: docs/routes.md."""
from __future__ import annotations

import argparse
from pathlib import Path

from langid32.commands import github, local


def parser() -> argparse.ArgumentParser:
    top = argparse.ArgumentParser(prog="langid32", description=__doc__)
    commands = top.add_subparsers(dest="command", required=True)

    setup = commands.add_parser("setup", help="prepare your GitHub repository: keys, Hugging Face token, dataset name")
    setup.add_argument("--dataset", help="Hugging Face dataset to publish to (default: same name as the GitHub repository)")
    setup.add_argument("--contact", help="address printed on the dataset card for removal requests")
    setup.add_argument("--new-export-key", action="store_true", help="replace the key that opens your builds (lost or shared by mistake)")
    setup.add_argument("--yes", action="store_true", help="do not ask for confirmation")

    dataset = commands.add_parser("dataset", help="build, follow, publish or download a dataset").add_subparsers(dest="action", required=True)
    build = dataset.add_parser("build", help="build a new dataset; nothing is published")
    build.add_argument("--where", choices=("github", "local"), default="github", help="default: on your GitHub repository")
    build.add_argument("--profile", choices=("release-40k", "release", "debug", "test"), default="release-40k")
    build.add_argument("--part", choices=("all", "main", "out_of_scope"), default="all", help="GitHub only")
    build.add_argument("--even-lengths", action="store_true", help="local only: also collect what even text lengths need")
    build.add_argument("--scoring-python", type=Path, help="local only: Python 3.11 with requirements-jql.txt (default: one is made)")
    build.add_argument("--device", default="auto", choices=("auto", "cpu", "cuda", "mps"), help="local only: for quality scoring")
    build.add_argument("--dry-run", action="store_true", help="local only: show the steps")
    build.add_argument("--yes", action="store_true")
    dataset.add_parser("status", help="where the last build and publication are on GitHub")
    publish = dataset.add_parser("publish", help="publish the last build to Hugging Face")
    publish.add_argument("--part", choices=("all", "main", "out_of_scope"), default="all")
    publish.add_argument("--run", type=int, help="publish this run instead of the latest (needs --part)")
    publish.add_argument("--yes", action="store_true")
    download = dataset.add_parser("download", help="get a published dataset from Hugging Face")
    download.add_argument("--repo", default=local.HUB)
    download.add_argument("--revision", help="branch, tag or commit (default: the latest)")
    download.add_argument("--folder", type=Path)

    fetch = dataset.add_parser("fetch", help="download your last build from GitHub and decrypt it, without publishing")
    fetch.add_argument("--run", type=int, help="selection run (default: the last one)")
    fetch.add_argument("--out-of-scope-run", type=int, help="run of the other languages (default: the last one)")
    fetch.add_argument("--folder", type=Path)

    commands.add_parser("models", help="list the models that can be trained")
    train = commands.add_parser("train", help="prepare a dataset, then train, compress, test and export the models you choose")
    train.add_argument("models", nargs="*", help="names from `langid32 models`; none: asks")
    train.add_argument("--data", type=Path, help="dataset folder (default: the most recent one)")
    train.add_argument("--set", action="append", default=[], metavar="NAME=VALUE", dest="settings",
                       help="change a setting of the recipe, e.g. --set hidden-dimension=256")
    train.add_argument("--name", help="folder name in models/")
    train.add_argument("--device", choices=("auto", "cpu", "cuda", "mps"))
    train.add_argument("--config", type=Path, default=local.ROOT / "config/langid32.toml")
    train.add_argument("--dry-run", action="store_true", help="show the steps")
    return top


def main(argv: list[str] | None = None) -> None:
    args = parser().parse_args(argv)
    if args.command == "setup":
        github.setup(args.dataset, args.contact, args.new_export_key, args.yes)
    elif args.command == "models":
        local.list_models()
    elif args.command == "train":
        local.train(args.models, args.data, local.parse_settings(args.settings), args.name, args.device, args.config.resolve(), args.dry_run)
    elif args.action == "status":
        github.status()
    elif args.action == "publish":
        github.publish(args.part, args.run, args.yes)
    elif args.action == "fetch":
        github.fetch(args.run, args.out_of_scope_run, args.folder, local.published_others)
    elif args.action == "download":
        local.download(args.repo, args.revision, args.folder)
    elif args.where == "github":
        if args.profile == "test":
            raise SystemExit("The test profile is for --where local; on GitHub the smallest is debug")
        github.build(args.profile, args.part, args.yes)
    else:
        import sys
        extra = ["--even-lengths"] * args.even_lengths + ["--dry-run"] * args.dry_run
        extra += ["--scoring-python", args.scoring_python] if args.scoring_python else []
        local.run(sys.executable, "corpus/build_local.py", "--profile", args.profile, "--device", args.device, *extra)


if __name__ == "__main__":
    main()
