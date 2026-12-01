"""Keep the supplied instructions and offline scene specific to this lab."""
from pathlib import Path
import json
import re

ROOT = Path(__file__).resolve().parents[2]
DAY = 18


def test_supplied_instructions_do_not_name_the_other_day():
    other = 19 if DAY == 18 else 18
    pattern = re.compile(r"(?<![A-Za-z0-9])(?:day|lab)[\s_-]*" + str(other) + r"(?!\d)", re.I)
    paths = [ROOT / "README.md", ROOT / "lab/results/README.md", ROOT / "lab/config/pytest.ini"]
    paths += list((ROOT / "docs").rglob("*.md"))
    paths += list((ROOT / "docs/guide").glob("*.html"))
    for path in paths:
        assert not pattern.search(path.read_text(encoding="utf-8")), f"Instructions refer to the other day: {path.relative_to(ROOT)}"
    for path in (ROOT / "lab/src").glob("*.ipynb"):
        notebook = json.loads(path.read_text(encoding="utf-8"))
        assert all(not pattern.search("".join(cell["source"])) for cell in notebook["cells"] if cell["cell_type"] == "markdown")
    result_readme = (ROOT / "lab/results/README.md").read_text(encoding="utf-8")
    assert f"Lab {DAY}" in result_readme
    assert ("run_manifest.json" in result_readme) == (DAY == 19)


def test_offline_guide_only_contains_the_assigned_lab_scene():
    builder = (ROOT / "lab/tools/build_guide.py").read_text(encoding="utf-8")
    script = (ROOT / "docs/guide/app.js").read_text(encoding="utf-8")
    own, other = ("crash-after", "changed-chunks") if DAY == 18 else ("changed-chunks", "crash-after")
    for content in (builder, script):
        assert own in content
        assert other not in content
