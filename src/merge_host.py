"""Apply shared TOML values while retaining host-only settings and comments."""
import sys
from pathlib import Path
import tomlkit

def overlay(original, shared):
    for key, value in shared.items():
        if isinstance(value, dict) and isinstance(original.get(key), dict):
            overlay(original[key], value)
        else:
            original[key] = value

document = tomlkit.parse(Path(sys.argv[1]).read_text())
document.pop("notify", None)
for selector in sys.argv[2:]:
    document.get("plugins", {}).pop(selector, None)
overlay(document, tomlkit.parse(sys.stdin.read()))
print(tomlkit.dumps(document), end="")
