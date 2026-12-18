import json

from app.logic.scoring import ROOT, build

if __name__ == "__main__":
    (ROOT / "quality.json").write_text(json.dumps(build(), indent=2) + "\n")
