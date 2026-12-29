# Prop-Maker · AI エージェント向けの 3D アセット制作

[English](README.md) · [한국어](README.ko.md) · [日本語](README.ja.md) · [简体中文](README.zh-CN.md) · [Español](README.es.md)

[![空冷エンジン、ケーブルリール、台車のレンダリングと元のメッシュを紹介する 20 秒のデモ](docs/demo.gif)](https://zoro1202.github.io/Prop-Maker/?lang=ja)

**[3D ギャラリーを開く](https://zoro1202.github.io/Prop-Maker/?lang=ja)** · **[スキルの ZIP をダウンロード](https://github.com/Zoro1202/Prop-Maker/releases/latest/download/prop-maker.zip)** · [ソースコード一式](https://github.com/Zoro1202/Prop-Maker/archive/refs/heads/main.zip) · [スキルの指示書](prop-maker/SKILL.md)

Prop-Maker は Blender で編集可能なゲーム用プロップを制作する [Agent Skill](https://agentskills.io/specification) です。Claude Code や Codex など、Agent Skills に対応するツールで使えます。付属の Python レシピはターミナルからも直接実行できます。

## プロンプト例と制作結果

**仕上がりは使用する AI モデルによって異なります。** 特に小型のモデルや複雑な指示が苦手なモデルでは、比率が崩れたり、エッジの流れや可動部の分け方に問題が生じたりすることがあります。下の画像は制作コードを確認し、調整した結果です。同じプロンプトを一度入力しても、結果が異なる場合があります。複雑なプロップでは、細部を作り込む前に大まかな形状とワイヤーフレームを確認してください。

| プロンプト例 | Blender でのレンダリング |
|---|---|
| 空冷水平対向 6 気筒エンジンを静的なプロップとして作ってください。冷却ファン、ベルト、プーリーを本体につなぎ、各シリンダーに冷却フィンを 8 枚ずつ設けてください。左右それぞれ 3 本の排気管を 1 本の集合管にまとめてください。 | ![6 本の吸気ファンネル、ベルト駆動の冷却ファン、左右の集合管を備えた空冷水平対向 6 気筒エンジン](docs/BoxerSix.jpg) |
| 印刷所で使う台車を、ひと続きの車体と 4 個の車輪で作ってください。車輪ごとに回転軸を設定し、左右のハンドルの長さをそろえ、すべての車輪が地面に接するようにしてください。 | ![4 個の車輪が独立して回転する台車](docs/TypeCart.png) |

[**BoxerSix**](prop-maker/assets/boxer_six.py) · 連結したメッシュ 1 個 · 元の頂点数 23,260 · 三角形数 46,668 · 4K PBR アトラス 1 セット

## インストール

お使いのエージェントに合わせて、下表のフォルダーに**スキルの ZIP** を展開します。展開先の直下に `prop-maker/SKILL.md` があることを確認してください。ソースコード一式をダウンロードした場合は、リポジトリのルートで Python 3.10 以降を使って表のコマンドを実行します。

| エージェント | 個人用スキルの保存先 | ソースからインストールするコマンド |
|---|---|---|
| [Claude Code](https://code.claude.com/docs/en/skills) | `~/.claude/skills/` | `python install.py claude` |
| [Codex](https://learn.chatgpt.com/docs/build-skills)、[Gemini CLI](https://geminicli.com/docs/cli/skills/)、[Copilot CLI](https://docs.github.com/en/copilot/how-tos/copilot-cli/customize-copilot/add-skills)、[OpenCode](https://opencode.ai/docs/skills/) | `~/.agents/skills/` | `python install.py shared` |
| [VS Code の GitHub Copilot](https://code.visualstudio.com/docs/agents/reference/agent-skills-reference) | `~/.copilot/skills/` | `python install.py copilot` |
| [Cursor](https://cursor.com/docs/context/skills) | `~/.cursor/skills/` | `python install.py cursor` |

`python install.py claude shared` のように複数のインストール先を指定できます。特定のプロジェクトだけで使う場合は、コマンドの末尾に `--project .` を付け、そのプロジェクトのルートで実行します。このとき、`install.py` はフルパスで指定してください。プロジェクト内の保存先は表の上から順に `.claude/skills/`、`.agents/skills/`、`.github/skills/`、`.cursor/skills/` です。インストール先に内容の異なるスキルがある場合、インストーラーは上書きしません。すでに別の場所の `prop-maker` が認識されている場合は、重複を避けるため、そちらを更新してください。

**ブラウザー版 Claude と Cowork** では、[スキルの ZIP](https://github.com/Zoro1202/Prop-Maker/releases/latest/download/prop-maker.zip) を [Claude のスキル設定](https://claude.ai/customize/skills/yours)からアップロードします。[アップロード形式](https://support.claude.com/en/articles/12512198-how-to-create-custom-skills)に合わせて、ZIP の最上位にはスキルフォルダーを 1 つだけ入れます。リモートセッションで一式を書き出すには、そのセッションから Blender を実行できる環境が必要です。

## エージェントへの依頼

新しいセッションを開始します。Claude Code では `/prop-maker`、Codex では `$prop-maker` で呼び出せます。依頼文の中で Prop-Maker を指定しても構いません。Gemini CLI では `/skills list` で利用可能なスキルを確認できます。ファイルの読み取りだけに対応しているエージェントには、付属フォルダーの構成を保ったまま [SKILL.md](prop-maker/SKILL.md) の場所を伝えてください。

```text
Prop-Maker を使って、印刷工房で活字を運ぶ台車とインキ収納棚を作ってください。
台車は車体を 1 つにまとめ、4 つの車輪がそれぞれ独立して回転するようにします。
左右の取っ手の長さをそろえ、すべての車輪が同じ高さで接地するようにしてください。
台車と収納棚で 4K のテクスチャアトラスを共有し、配置例も見せてください。
```

寸法、取り付け面、可動部、普段のカメラとモデルの距離を伝えてください。エージェントはお使いの言語で回答します。サンプルカタログの既定言語は英語です。Blender の書き出しコマンドに `--lang ko` を付けると韓国語で生成できます。

## サンプルの実行

![活字を運ぶ台車、インキ収納棚、ケーブルリール、2 種類の作業灯を配置した印刷工房](docs/PrintCorner.png)

以下のコマンドはリポジトリのルートで実行します。スキルの ZIP を展開した場合は、`prop-maker/` が入っている親フォルダーから実行します。出力先には毎回、新しいフォルダーを指定してください。

| 実行環境 | できること |
|---|---|
| Python 3.10 以降 | 寸法とメッシュの接続を検証できます。形状確認用に、作成時の面構成と組み立てた状態の部品位置を保った編集可能な OBJ と、基本色を指定した MTL を書き出せます。 |
| Blender 4.5 LTS / 5.2 LTS / 5.3 | UV 展開、面の交差チェック、PBR マップのベイクを行い、成果物一式を書き出します。Python と NumPy は Blender に同梱されています。 |
| Unity 6 と URP | 必要に応じて、書き出した FBX とマテリアルを参照するプレハブを作成できます。 |

```sh
python prop-maker/scripts/make.py --validate-only
python prop-maker/scripts/make.py --draft-obj --out ./shape-draft
```

OBJ と対応する MTL は同じフォルダーに置いてください。形状確認用のデータには UV、ベイク済みテクスチャ、ピボット情報、配置例が含まれません。一式を書き出すには、同じレシピを Blender で実行します。

```sh
blender --background --factory-startup -t 4 --python-exit-code 1 --python prop-maker/scripts/make.py -- --out ./example-output --size 4096
```

Blender が `PATH` に登録されていない場合は、実行ファイルのフルパスを指定します。PowerShell でパスを引用符で囲む場合は、その前に `&` を付けます。出力結果は `example-output/index.html` を開いて確認できます。

| 出力先 | 内容 |
|---|---|
| `Blender/` | 編集可能なモデル一式とシーンの配置例 |
| `Models/` | 可動部ごとにピボットを設定したモデル別の FBX ファイル |
| `GLB/` | PBR テクスチャを埋め込んだモデル一式と配置例 |
| `Textures/` | BaseColor、Normal、ORM、Mask |
| `UV/` | 共有アトラスごとにメッシュを色分けした UV0 展開図 |
| `Previews/` | モデル単体と配置例のレンダリング画像 |
| `Manifest.json` | 寸法、ピボット、シェル数、元のモデルと GLB の頂点数、シーム、UV アイランド、配置情報 |

車輪にはそれぞれ独立したピボットがあります。ハブからリム、タイヤまで断面が連続した 1 つのメッシュを、4 つの車輪で共有しています。

## 空冷水平対向 6 気筒エンジン

左右のバンクに 3 気筒ずつ配置しました。クランクケースのフランジから伸びるエッジは、各シリンダーの 8 枚の冷却フィンを通ってヘッドまで続きます。プラグコードは燃料レール上のクリップを通り、各バンクの下では 3 本の排気管が 1 本の集合管にまとまります。

| 元のエッジ | フライホイール側 |
|---|---|
| ![冷却ファン、ベルト、シリンダー周りのエッジ](docs/BoxerWire.jpg) | ![背面の燃料配管とフライホイールのフランジ](docs/BoxerRear.jpg) |

<details>
<summary>シリンダーの拡大図と同じ角度のワイヤーフレーム</summary>

| マテリアル適用後 | エッジの流れ |
|---|---|
| ![フィンの前を通るオイル配管とタイミングカバー](docs/BoxerDetail.jpg) | ![同じ位置で見た配管とシリンダーのエッジ](docs/BoxerLoops.jpg) |

</details>

外観用の静的な小物で、ファンとプーリーも本体に固定されています。オフラインギャラリーで **Loop transition → BoxerSix** を選ぶと UV シームを確認できます。以下のコマンドはモデルと標準照明のプレビューを生成します。掲載画像にはスタジオ照明を使用しています。

```sh
python prop-maker/scripts/make.py --recipe prop-maker/assets/boxer_six.py --validate-only
blender --background --factory-startup -t 4 --python-exit-code 1 --python prop-maker/scripts/make.py -- --recipe prop-maker/assets/boxer_six.py --out ./boxer-six --size 4096
blender --background --disable-autoexec ./boxer-six/Blender/boxer-six.blend --python-exit-code 1 --python prop-maker/scripts/check_blend.py -- --collection BoxerSix --body BoxerSix
```

## ケーブルリールのシルエットとエッジの流れ

![テクスチャを外したリールを正面、斜め、側面から見た様子](docs/ReelShape.png)

[ケーブルリール](prop-maker/assets/printshop_reel.py)を同じ縮尺で 3 方向から見た図です。正面からはケーブルがリールから離れる位置がわかります。側面からはドラムの上を通る 3 本のケーブルと、その間の隙間が見えます。巻いたケーブルはメッシュで形を作り、埋め込まれたねじや浅い環状の溝はノーマルマップで表現しました。

| 変更前のケーブルの取り出し口 | 連続した巻き線 | 4K マテリアルを適用した仕上がり |
|---|---|---|
| ![ドラムの側面から突き出したケーブル](docs/ReelBefore.png) | ![ケーブルに沿って続く四角面のループと赤い UV シーム](docs/ReelAfter.png) | ![完成した壁掛け式リール](docs/CordReel.png) |
| 三角形 662 個 · 元の頂点数 333 | 三角形 1,332 個 · 元の頂点数 668 | 閉じたシェル 1 個 · UV アイランド 14 個 |

ケーブルは巻き軸の奥から手前に向かって巻いています。垂れ下がる部分は最後のひと巻きと断面の 8 頂点を共有し、その位置の接線に沿って伸びています。ドラムとケーブルは円周方向の分割位置をそろえました。余分なエッジは取り付け板の平らな面で終わらせ、面取りした外周の各ループには角を作る 8 頂点だけを残しています。

カタログでは部品ごとに元のモデルと GLB の頂点数を比較できます。リールの頂点数は元のモデルで 668 ですが、UV や法線の境界で頂点が分かれるため、書き出した GLB では 973 になります。車輪は部品表に 1 つずつ表示されますが、GLB 内では同じメッシュを共有します。

## 可動部とエッジの流れ

動かせそうな部品があり、用途が決まっていない場合は、モデリングの前にエージェントが確認します。固定式、可動部のピボット設定、アニメーション付きのいずれかを指定してください。付属のエクスポーターはピボットを保持し、ジョイントの情報をマニフェストに記録します。アニメーションは別途作成します。

| 固定式の水平対向6気筒エンジン | シリンダー1本の断面 |
|---|---|
| ![固定式の水平対向6気筒エンジン](docs/FlatSix.png) | ![シリンダー1本の断面](docs/FinSection.png) |
| プーリーと36枚の冷却フィンは本体とつながり、1つの閉じたシェルを構成します。 | オレンジ色の線は6枚のフィンを通る切断面の輪郭、水色の線はケースとの接合部です。 |

[エンジンのレシピ](prop-maker/assets/flat_six.py)では、平らなフランジでエッジを4本から8本に増やします。8頂点の断面を各フィンの根元から先端、次の根元までつなげます。軸受とプーリーは16頂点を共有します。モデル全体で元の頂点数は2,600、三角形数は5,196です。

```sh
python prop-maker/scripts/make.py --recipe prop-maker/assets/flat_six.py --validate-only
blender --background --factory-startup -t 4 --python-exit-code 1 --python prop-maker/scripts/make.py -- --recipe prop-maker/assets/flat_six.py --out ./flat-six --size 4096
```

Blender で直接作成したファイルは、[メッシュ検査ツール](prop-maker/scripts/check_blend.py)でプロップごとに確認できます。独立して動かすオブジェクトだけを `--moving` の後に指定します。検査対象は現在の姿勢です。

```sh
blender --background --disable-autoexec ./flat-six/Blender/flat-six.blend --python-exit-code 1 --python prop-maker/scripts/check_blend.py -- --collection FlatSix --body FlatSix
```

## メッシュパターン集

[パターン集](prop-maker/references/patterns.md)から構造を選び、資料に合わせて寸法を調整します。アーチ形の開口部、段差のある屋根、矩形断面、ケーブルの巻き付け、放熱フィン、頂点数の異なるループの接続に対応します。奥まった窓枠と手前に出た引き出しの取っ手には同じ矩形断面を使います。

| [ArchedOpening](prop-maker/assets/portal.py) | [panel_profile](prop-maker/assets/sash.py) | [roof_courses](prop-maker/assets/canopy.py) |
| --- | --- | --- |
| ![アーチと開き戸](docs/PortalOpen.png) | ![奥まった固定窓](docs/Sash.png) | ![6 段のスレート屋根](docs/Canopy.png) |
| 284 頂点 · 564 三角形 | 92 頂点 · 180 三角形 | 38 頂点 · 72 三角形 |

細部を繰り返す前に、無着色の形状を資料と同じ角度から比較します。この例では壁の開口を 9 点で調べ、扉を外側に 1 度ずつ回して接触を確認します。モデルに合わせてローカル軸、検査距離、回転軸と角度を調整してください。

`patterns.html` をローカルで開くと、メッシュを回転し、色・エッジ・UV シームの表示を切り替えて寸法ごとの形状を比較できます。各バリエーションの Python コードも収録しています。`--lang ko` を指定すると韓国語で開きます。

```sh
python prop-maker/scripts/patterns.py --list
python prop-maker/scripts/patterns.py --show panel_profile
python prop-maker/scripts/patterns.py --gallery ./patterns.html
python prop-maker/scripts/make.py --recipe prop-maker/assets/canopy.py --validate-only
blender --background --factory-startup -t 4 --python-exit-code 1 --python prop-maker/scripts/make.py -- --recipe prop-maker/assets/portal.py --out ./portal --size 2048
blender --background --disable-autoexec ./portal/Blender/portal.blend --python-exit-code 1 --python prop-maker/scripts/check_blend.py -- --body Portal_Body --moving Portal_Leaf --opening Portal_Leaf Y .5 --swing Portal_Leaf Z -90
```

## 静的プロップの UV

どちらの UV 方式でも、各剛体は閉じた 1 つのシェルで構成します。既定ではシームに沿って UV を展開し、反転と重複を確認してから色と法線を UV0 に転写します。従来のタイルを繰り返す場合は `unwrap=False` を指定します。Blender ファイルには BaseColor、Normal、ORM が埋め込まれます。

![印刷工房の共有アトラスに配置した UV アイランド](docs/Workshop.svg)

5 種類のプロップで 1 枚の 4K アトラスを共有しています。車輪は 1 つ分だけ展開しています。カタログから UV 展開図を開くと、シームの数やアイランドの間隔を確認できます。

```text
Prop-Maker で壁掛け式のリールを 1 つの閉じたシェルとしてモデリングしてください。
巻いたケーブルのエッジループを先端までつなぎ、浅い溝とねじはノーマルマップにベイクしてください。
テクスチャを外して正面・斜め・側面から見た形を示し、同じ角度で変更前後のワイヤーフレームと頂点数を比較してください。
```

## 別のプロップを作る

[モデリングガイド](prop-maker/references/authoring.md)にある展示台のサンプルを `my_props.py` として保存します。`build()` の中でパレット、メッシュ、部品、配置を定義します。より複雑な形状を作るときは[印刷工房のレシピ](prop-maker/assets/printshop.py)を参考にしてください。`--recipe` は Python コードを実行するため、事前にレシピの内容を確認してください。

```sh
python prop-maker/scripts/make.py --recipe ./my_props.py --validate-only
blender --background --factory-startup -t 4 --python-exit-code 1 --python prop-maker/scripts/make.py -- --recipe ./my_props.py --out ./my-output --size 2048
```

アトラスのサイズは 1024、2048、4096 から選べます。プレビューのレンダリングを省く場合は `--skip-render` を付けます。外部 PBR マップの利用方法、ウェザリング、表面の凹凸については[マテリアルガイド](prop-maker/references/materials.md)をご覧ください。

[Unity URP](prop-maker/references/unity.md) を使う場合は、[インポーター](prop-maker/assets/Editor/PropMakerImporter.cs)を `Assets/Editor` にコピーします。**Tools → Prop Maker → Import Folder...** を選び、`Manifest.json` が入っているフォルダーを指定します。配置例のプレハブは `Assets/PropMaker/<slug>/Layouts` に作成されます。ゲーム内の動作、コライダー、配置はご自身のシーンで設定してください。

## ライセンス

[MIT ライセンス](LICENSE) · Copyright (c) 2026 Zoro1202
