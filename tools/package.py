"""Build installable and full source archives from explicit, public project files."""

import re
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo


ROOT = Path(__file__).resolve().parents[1]
NAME = "deterministic-guardrails"
RUNTIME = ("SKILL.md", "LICENSE", "references/*.md", "scripts/*.py")
SOURCE = RUNTIME + (
    "README.md", "CONTRIBUTING.md", "CHANGELOG.md", ".gitignore", ".github/workflows/validate.yml",
    "assets/logo.png", "assets/workflow.svg", "assets/verification.svg",
    "tools/package.py", "examples/*.md", "examples/*.json",
    "examples/file-size/AGENTS.md", "examples/file-size/eslint.config.mjs",
    "examples/file-size/src/sum.js", "evals/*.py",
    "evals/*.json", "evals/*.md", "evals/files/**/*.md", "evals/files/**/*.py",
    "evals/files/**/*.ts", "evals/files/**/*.json", "evals/files/**/*.yml",
    "evals/files/**/*.java", "evals/files/java/Makefile",
)


def version():
    header = (ROOT / "SKILL.md").read_text(encoding="utf-8").split("---", 2)[1]
    return re.search(r'^  version: "(\d+\.\d+\.\d+)"$', header, re.M)[1]


def package(destination):
    destination.mkdir(parents=True, exist_ok=True)
    for suffix, patterns in (("", RUNTIME), ("-source", SOURCE)):
        target = destination / f"{NAME}-v{version()}{suffix}.zip"
        files = sorted({p for pattern in patterns for p in ROOT.glob(pattern)})
        with ZipFile(target, "w") as archive:
            for path in files:
                if path.is_symlink() or path.resolve() != path or not path.is_file():
                    raise ValueError(f"Expected a regular project file at {path}")
                entry = ZipInfo(f"{NAME}/{path.relative_to(ROOT).as_posix()}")
                entry.create_system = 3
                entry.external_attr = 0o100644 << 16
                archive.writestr(entry, path.read_bytes(), compress_type=ZIP_DEFLATED)
        yield target


if __name__ == "__main__":
    for archive_path in package(ROOT / "dist"):
        print(archive_path.name)
