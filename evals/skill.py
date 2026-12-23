"""Load the renderer by path so tests can use the hyphenated skill directory."""

from runpy import run_path

from tools.package import SKILL_DIR


render = run_path(str(SKILL_DIR / "scripts/render_report.py"))["render"]
