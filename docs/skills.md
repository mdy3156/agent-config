# Skills一覧

公開Skillsの本体はリポジトリに含めません。`skills/requirements.json` がSkill名と取得元の一覧です。`install.sh` と `update.sh` はVercelのskills CLIを使い、実行時点の最新版を取得して導入します。

## 公開Skills

| Skills | 公開元 |
| --- | --- |
| playwright, jupyter-notebook | [openai/skills](https://github.com/openai/skills/tree/main/skills/.curated) |
| imozuru | [MaryCache/imozuru](https://github.com/MaryCache/imozuru) |
| tsuzuri | [MaryCache/tsuzuri](https://github.com/MaryCache/tsuzuri) |
| colab-operator | [googlecolab/google-colab-cli](https://github.com/googlecolab/google-colab-cli/tree/main/skills/colab-operator) |
| kaggle-cli | [Kaggle/kaggle-cli](https://github.com/Kaggle/kaggle-cli/tree/main/skills) |
| natural-japanese | [coji/natural-japanese](https://github.com/coji/natural-japanese) |
| yomiyasu | [nanaism/yomiyasu](https://github.com/nanaism/yomiyasu) |
| explore-methods, record-knowledge, curate-knowledge, continue-work | [mdy3156/project-workflows](https://github.com/mdy3156/project-workflows) |

Obsidian 関連のスキルは共通プラグイン `obsidian` から導入します。

以前の独自改変版7個は廃止しました。PDF抽出手順、Notebookの出力先処理、科学図版の追加スクリプト、日本語文章規範の分割などのローカル変更は引き継ぎません。スキル本文は公開元のものを使います。

`imozuru`、`tsuzuri` と project-workflows の4件は、スキル名を明示したときだけ使います。agy と Claude Code ではスキルのフロントマターに `disable-model-invocation: true` を設定します。Codex では導入・更新時に各スキルの `agents/openai.yaml` で `policy.allow_implicit_invocation` を `false` に設定します。

取得するファイルの範囲はskills CLIに従います。各Skillのライセンスは公開元を参照してください。

## ローカル管理

- `latex-documents`：ユーザー固有のLaTeX Workshopレシピと数式番号の規約。

`custom` は作者を断定する分類ではなく、このリポジトリで直接保守するという扱いです。

## Codexが管理するもの

imagegen、openai-docs、skill-creator、skill-installerなどの付属Skillsは、Codex側の管理に任せます。古い `.system/` のコピーは削除しました。プラグインの本体やキャッシュもGitに含めません。

管理中のスキルを依存一覧や `custom/` から外すと、次回の更新時にバックアップへ移します。
