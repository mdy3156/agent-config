# agent-config

Codex、Antigravity CLI（agy）、Claude Code で使うスキルと、Codex の設定・プラグインを管理します。

## 導入と更新

セットアップに必要なツールは [uv](https://docs.astral.sh/uv/getting-started/installation/) だけです。[リポジトリをダウンロード](https://github.com/mdy3156/agent-config/archive/refs/heads/main.zip)して展開し、そのフォルダで使いたいエージェントのコマンドを実行します。

```sh
./setup.sh codex       # Codex のスキル・設定・プラグイン
./setup.sh agy         # Antigravity CLI のスキル
./setup.sh claudecode  # Claude Code のスキル
```

初回も更新時も同じコマンドを使います。対象を省略すると Codex が選ばれます。Python と Node.js は uv が用意し、Git が見つからない場合は一時ディレクトリに取得します。

- `--dry-run` で変更予定を確認できます。初回は実行環境の取得に通信が発生します。
- `--home` で配置先を指定できます。リポジトリは配置先とは別のディレクトリに置いてください。
- Windows の PowerShell では `uv run src/manage.py setup codex` のように実行します。WSL と Windows はそれぞれの環境で実行してください。

## Codex の設定

プラグインの取得には Codex へのログインが必要です。Codex CLI が見つからない場合は、セットアップ時に npx で公式 CLI を実行します。配置先は `$CODEX_HOME`、未設定なら `~/.codex` です。`--codex-home /path/to/codex` でも変更できます。

共通プラグイン12個はCLIで自動導入します。アプリ付属11件の有効状態は `plugins.json` の `app_plugins` で別に管理し、その環境で提供されるものに適用します。付属設定を反映する環境では、先にアプリを一度起動してください。本体と実行環境の導入・更新はアプリが管理します。

## 管理するファイル

| ファイル | 用途 |
| --- | --- |
| [src/](src/) | セットアップとプラグイン管理の実装 |
| [config.toml](config.toml) | 共通設定 |
| [AGENTS.md](AGENTS.md) | Codexの共通指示（現在は空） |
| [skills/requirements.json](skills/requirements.json) | 公開Skillsの名前と取得元 |
| [skills/custom/](skills/custom/) | 自作Skills |
| [plugins.json](plugins.json) | 共通プラグインとアプリ付属の設定 |

一覧と取得元は [Skills](docs/skills.md)・[プラグイン](docs/plugins.md) を参照してください。各Skillが使うCLIは別途導入してください。

公開Skillsを追加するには `skills/requirements.json` に名前と取得元を追記し、対象のエージェントを指定して `./setup.sh` を実行します。プラグインの一覧を保存・確認する場合は次のコマンドを使います。

```sh
uv run src/manage.py snapshot-plugins  # 現在の一覧をplugins.jsonに保存
uv run src/manage.py check-plugins     # 共通プラグインの導入状態と、その環境のアプリ付属設定を確認
```

`snapshot-plugins` の実行後は `git diff -- plugins.json` を確認してください。他の環境向けのアプリ付属設定は保持します。両コマンドとも `--codex-home` に対応しています。

## 既存設定とバックアップ

- `config.toml` と `AGENTS.md` は置き換えます。変更前のファイルと同名Skillsは `$CODEX_HOME/backups/codex-config/<日時>/` に退避します。
- 公開Skillsはコピーします。自作SkillsはmacOS・Linux・WSLではリンク、Windowsではコピーします。リンクを使う環境でリポジトリを移動したら再実行してください。
- 導入した項目は環境ごとに `$CODEX_HOME/codex-config-managed.json` に記録します。次回の導入・更新で一覧から外れたスキルはバックアップに退避し、共通プラグインはCLIで削除します。アプリ付属プラグインは管理していた有効化設定だけを外します。
- 記録のない環境では初回に管理を開始します。手動で追加した項目や、以前の導入元が分からない項目はそのまま残ります。
- プラグインの更新途中で失敗した場合、導入済みの分は自動で巻き戻しません。原因を解消して再実行してください。

復元する場合はCodexを終了し、復元先にある同名のファイル・ディレクトリ・リンクを外してから、バックアップを元の場所へ戻してください。

## テスト

```sh
uv run --no-project --python ">=3.11" python -m unittest discover -s tests -v
```
