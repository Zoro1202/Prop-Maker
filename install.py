"""Copy Prop-Maker into selected skill folders, or build the upload ZIP."""
import argparse
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED

ROOT = Path(__file__).resolve().parent
SOURCE = ROOT / "prop-maker"
TARGETS = {"claude": ".claude", "shared": ".agents", "copilot": ".copilot", "cursor": ".cursor"}


def payload():
    # Only include resources used by the skill, never a local cache or render.
    patterns = ("SKILL.md", "LICENSE", "agents/openai.yaml", "assets/*.html", "assets/*.py",
                "assets/catalog_ko.json", "assets/Editor/*.cs", "references/*.md", "scripts/*.py")
    files = {}
    for pattern in patterns:
        for path in sorted(SOURCE.glob(pattern)):
            if path.name.startswith("."):
                continue
            if path.is_symlink() or not path.resolve().is_relative_to(SOURCE.resolve()):
                raise ValueError(f"Expected a file inside the skill: {path}")
            files[path.relative_to(SOURCE)] = path.read_bytes()
    for name in ("SKILL.md", "LICENSE", "scripts/make.py", "scripts/draft_obj.py"):
        if Path(name) not in files:
            raise ValueError(f"Missing skill file: {name}")
    return files


def package(files):
    dest = ROOT/"dist/prop-maker.zip"
    dest.parent.mkdir(exist_ok=True)
    with TemporaryDirectory(dir=dest.parent) as temp:
        archive = Path(temp)/dest.name
        with ZipFile(archive, "w") as z:
            for name, data in files.items():
                info = ZipInfo((Path(SOURCE.name)/name).as_posix())
                info.create_system = 3
                info.external_attr = 0o100644 << 16
                z.writestr(info, data, compress_type=ZIP_DEFLATED)
        archive.replace(dest)
    print(dest)


def install(files, root, targets, project):
    pending = []
    for target in dict.fromkeys(targets):
        base = ".github" if project and target == "copilot" else TARGETS[target]
        dest = root/base/"skills"/SOURCE.name
        if dest.exists() or dest.is_symlink():
            if any(not (dest/p).is_file() or (dest/p).read_bytes()!=data
                   for p,data in files.items()):
                raise FileExistsError(f"Existing copy differs, left untouched: {dest}")
            print("Already installed", dest)
        else:
            pending.append(dest)
    for dest in pending:
        dest.parent.mkdir(parents=True, exist_ok=True)
        with TemporaryDirectory(dir=dest.parent) as temp:
            stage = Path(temp)/SOURCE.name
            for name,data in files.items():
                path = stage/name
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_bytes(data)
            stage.rename(dest)
        print("Installed", dest)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("targets", nargs="*", help="One or more of "+", ".join(TARGETS))
    parser.add_argument("--project", type=Path, help="An existing project directory (default: personal install)")
    parser.add_argument("--pack", action="store_true", help="Build dist/prop-maker.zip only")
    args = parser.parse_args()
    if args.pack and not (args.targets or args.project):
        package(payload())
        return
    if args.pack or not args.targets or set(args.targets)-TARGETS.keys():
        parser.error("Choose one or more targets, or use --pack alone")
    root = args.project or Path.home()
    if not root.is_dir():
        parser.error("Project directory does not exist")
    try:
        install(payload(), root.resolve(), args.targets, args.project is not None)
    except (OSError, ValueError) as error:
        parser.error(str(error))


if __name__ == "__main__":
    main()
