# agent-config

## 前提

- [uv](https://docs.astral.sh/uv/getting-started/installation/)
- 対象エージェントの CLI（Codex / Antigravity CLI / Claude Code）

## セットアップ

| コマンド | 更新するもの |
| --- | --- |
| `./setup.sh codex` | `$CODEX_HOME`（未設定時は `~/.codex`）の [`config.toml`](config/config.toml)、`AGENTS.md`、[スキル](docs/skills.md)（`skills/`）、[プラグイン](docs/plugins.md) |
| `./setup.sh agy` | `~/.gemini/config/skills/` の[スキル](docs/skills.md) |
| `./setup.sh claudecode` | `$CLAUDE_CONFIG_DIR/skills/`（未設定時は `~/.claude/skills/`）の[スキル](docs/skills.md) |
