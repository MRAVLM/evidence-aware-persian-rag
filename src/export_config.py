"""Export the frozen run configuration into machine-readable files.

`configs/config.yaml` is the single source: the JSON files and the prompt texts
written here are derived from it, so no value in the paper's configuration tables
is typed by hand.  Existing exports are never overwritten.

    python src/export_config.py
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
CONFIG = ROOT / "configs" / "config.yaml"
OUT = ROOT / "configs"


def dump(name: str, payload) -> None:
    path = OUT / f"{name}.json"
    if path.exists():
        print(f"kept   {path.name} (already present)")
        return
    path.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"wrote  {path.name}")


def main() -> int:
    config = yaml.safe_load(CONFIG.read_text(encoding="utf-8"))
    for section in ("retrieval", "chunking", "generation", "gate"):
        dump(f"{section}_config", config[section])
    prompts = OUT / "prompts"
    prompts.mkdir(exist_ok=True)
    for key, text in config["prompts"].items():
        path = prompts / f"{key}.txt"
        if path.exists():
            print(f"kept   prompts/{path.name}")
            continue
        path.write_text(text.rstrip("\n") + "\n", encoding="utf-8")
        print(f"wrote  prompts/{path.name}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
