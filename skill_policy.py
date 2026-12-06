"""Apply Codex's explicit-invocation policy to staged skills."""
from pathlib import Path
import sys

import yaml


for directory in sys.argv[1:]:
    path = Path(directory) / "agents" / "openai.yaml"
    metadata = yaml.safe_load(path.read_text(encoding="utf-8")) if path.exists() else {}
    metadata = metadata or {}
    metadata.setdefault("policy", {})["allow_implicit_invocation"] = False
    path.parent.mkdir(exist_ok=True)
    path.write_text(yaml.safe_dump(metadata, allow_unicode=True, sort_keys=False), encoding="utf-8")
