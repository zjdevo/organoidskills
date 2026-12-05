from pathlib import Path
import re

import yaml


ROOT = Path(__file__).resolve().parents[1]
SKILLS = ROOT / ".agents" / "skills"
ROUTER = SKILLS / "organoid-analysis"
ORGANS = {"intestine", "liver", "brain", "kidney", "lung", "pancreas"}


def test_discovery_and_manifest_paths():
    paths = set(SKILLS.glob("*/SKILL.md"))
    expected = {ROUTER / "SKILL.md"} | {SKILLS / f"organoid-{organ}" / "SKILL.md" for organ in ORGANS}
    assert paths == expected
    for path in paths:
        data = yaml.safe_load(path.read_text(encoding="utf-8").split("---", 2)[1])
        assert data["name"] == path.parent.name and data["description"]

    manifest = yaml.safe_load((ROUTER / "manifest.yaml").read_text(encoding="utf-8"))
    assert set(manifest["axes"]["organ"]["values"]) == ORGANS | {"unknown"}
    assert manifest["axes"]["organ"]["values"]["unknown"] is None
    for axis in manifest["axes"].values():
        assert all((ROUTER / path).is_file() for path in axis["values"].values() if path)
    assert all((ROUTER / path).is_file() for path in manifest["always_load"])
    assert all((ROUTER / path).is_file() for path in manifest["references"].values())


def test_skill_links_resolve_and_evidence_ids_exist():
    for path in SKILLS.glob("**/*.md"):
        document = path.read_text(encoding="utf-8")
        for target in re.findall(r"\]\(([^\s)]+)\)", document):
            if "://" not in target and not target.startswith("#"):
                assert (path.parent / target.split("#")[0]).is_file(), (path, target)
    index = (ROUTER / "references" / "literature-index.md").read_text(encoding="utf-8")
    for path in SKILLS.glob("organoid-*/references/evidence-matrix.md"):
        start, end = re.search(r"([A-Z]+-\d\d) 至 ([A-Z]+-\d\d)", path.read_text(encoding="utf-8")).groups()
        prefix, first = start.split("-")
        assert all(f"| {prefix}-{number:02} |" in index for number in range(int(first), int(end[-2:]) + 1))

