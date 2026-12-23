"""Build standalone skill, source and OpenAI plugin archives."""

import json
import re
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo


ROOT = Path(__file__).resolve().parents[1]
NAME = "deterministic-guardrails"
SKILL_DIR = ROOT / "skills" / NAME
RUNTIME = (
    "SKILL.md", "LICENSE",
    "references/discovery.md", "references/infrastructure.md", "references/reports.md",
    "references/rollout.md", "references/selection.md", "references/signals.md",
    "references/tasks.md", "references/verification.md",
    "scripts/export_tasks.py", "scripts/render_report.py",
)
SOURCE_ONLY = (
    "README.md", "CONTRIBUTING.md", "CHANGELOG.md", "LICENSE", ".gitignore", ".github/workflows/validate.yml",
    "assets/workflow.svg", "assets/verification.svg",
    "tools/package.py", "examples/*.md", "examples/*.json",
    "examples/file-size/AGENTS.md", "examples/file-size/eslint.config.mjs",
    "examples/file-size/src/sum.js", "evals/*.py",
    "evals/*.json", "evals/*.md", "evals/files/**/*.md", "evals/files/**/*.py",
    "evals/files/**/*.ts", "evals/files/**/*.json", "evals/files/**/*.yml",
    "evals/files/**/*.java", "evals/files/java/Makefile",
)


def version():
    header = (SKILL_DIR / "SKILL.md").read_text(encoding="utf-8").split("---", 2)[1]
    return re.search(r'^  version: "(\d+\.\d+\.\d+)"$', header, re.M)[1]


def package(destination):
    release = version()
    manifest = ROOT / "plugin.json"
    metadata = json.loads(manifest.read_text(encoding="utf-8"))
    if metadata.get("name") != NAME or metadata.get("version") != release:
        raise ValueError("Keep the name and version in plugin.json and SKILL.md in sync")

    destination.mkdir(parents=True, exist_ok=True)
    runtime = [SKILL_DIR / file for file in RUNTIME]
    plugin = [manifest, ROOT / "assets/logo.png", *runtime]
    source = set(plugin) | {p for pattern in SOURCE_ONLY for p in ROOT.glob(pattern)}
    for suffix, base, prefix, files in (
        ("", SKILL_DIR, NAME, sorted(runtime)),
        ("-source", ROOT, NAME, sorted(source)),
        ("-openai", ROOT, "", plugin),
    ):
        target = destination / f"{NAME}-v{release}{suffix}.zip"
        with ZipFile(target, "w") as archive:
            for path in files:
                if path.is_symlink() or path.resolve() != path or not path.is_file():
                    raise ValueError(f"Expected a regular project file at {path}")
                entry = ZipInfo((Path(prefix) / path.relative_to(base)).as_posix())
                entry.create_system = 3
                entry.external_attr = 0o100644 << 16
                archive.writestr(entry, path.read_bytes(), compress_type=ZIP_DEFLATED)
        yield target


if __name__ == "__main__":
    for archive_path in package(ROOT / "dist"):
        print(archive_path.name)
