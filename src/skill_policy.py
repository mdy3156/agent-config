"""Apply the selected agent's explicit-invocation policy to staged skills."""
from pathlib import Path
import re
import sys

import yaml


for directory in sys.argv[2:]:
    if sys.argv[1] != "codex":
        path = Path(directory) / "SKILL.md"
        text = path.read_text(encoding="utf-8")
        match = re.match(r"\A---[ \t]*\n(.*?)^---[ \t]*(?:\n|$)", text, re.M | re.S)
        if not match:
            raise ValueError(f"Missing skill frontmatter in {path}")
        metadata = yaml.safe_load(match[1])
        metadata["disable-model-invocation"] = True
        header = yaml.safe_dump(metadata, allow_unicode=True, sort_keys=False)
        path.write_text("---\n" + header + "---\n" + text[match.end():], encoding="utf-8")
        continue
    path = Path(directory) / "agents" / "openai.yaml"
    metadata = yaml.safe_load(path.read_text(encoding="utf-8")) if path.exists() else {}
    metadata = metadata or {}
    metadata.setdefault("policy", {})["allow_implicit_invocation"] = False
    path.parent.mkdir(exist_ok=True)
    path.write_text(yaml.safe_dump(metadata, allow_unicode=True, sort_keys=False), encoding="utf-8")
