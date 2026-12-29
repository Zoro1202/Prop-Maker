# Prop-Maker · 面向 AI 智能体的 3D 资产制作

[English](README.md) · [한국어](README.ko.md) · [日本語](README.ja.md) · [简体中文](README.zh-CN.md) · [Español](README.es.md)

[![20 秒演示，对照查看风冷发动机、电缆卷盘和手推车的渲染图与原始网格](docs/demo.gif)](https://zoro1202.github.io/Prop-Maker/?lang=zh-CN)

**[打开 3D 模型库](https://zoro1202.github.io/Prop-Maker/?lang=zh-CN)** · **[下载技能 ZIP 包](https://github.com/Zoro1202/Prop-Maker/releases/latest/download/prop-maker.zip)** · [完整源码](https://github.com/Zoro1202/Prop-Maker/archive/refs/heads/main.zip) · [技能说明](prop-maker/SKILL.md)

Prop-Maker 是一项用于在 Blender 中制作可编辑游戏道具的[智能体技能](https://agentskills.io/specification)，适用于 Claude Code、Codex 等支持 Agent Skills 的工具。你也可以直接在终端运行随附的 Python 示例。

## 提示词示例与制作结果

**生成质量会因所用的 AI 模型而异。** 小型模型或处理复杂指令能力较弱的模型可能把握不准比例、破坏布线，或错误地拆分活动部件。下图展示的是经过检查和调整的建模代码生成的结果。仅输入一次相同的提示词，得到的结果可能不同。制作复杂道具时，建议先检查基本形体和线框，再添加细节。

| 提示词示例 | Blender 渲染图 |
|---|---|
| 制作一台静态的风冷水平对置六缸发动机。将冷却风扇、皮带和皮带轮与机体连成一体。每个气缸配 8 片散热片，每侧的 3 根排气管汇入同一根集气管。 | ![配有六个进气喇叭口、皮带驱动的冷却风扇和两侧排气集管的风冷水平对置六缸发动机](docs/BoxerSix.jpg) |
| 制作一辆印刷车间用的手推车，车身为一个连通网格，另有 4 个车轮。为每个车轮单独设置旋转轴心，确保两侧把手等长、4 个车轮都能接触地面。 | ![四个车轮可独立转动的手推车](docs/TypeCart.png) |

[**BoxerSix**](prop-maker/assets/boxer_six.py) · 1 个连通网格 · 23,260 个原始顶点 · 46,668 个三角形 · 1 套 4K PBR 贴图集

## 安装

在下表中找到你使用的智能体，将**技能 ZIP 包**解压到对应的目录下。解压后，该目录中应有 `prop-maker/SKILL.md`。如果下载的是完整源码，请在仓库根目录下用 Python 3.10 或更高版本运行对应的安装命令。

| 智能体 | 个人技能目录 | 从源码安装 |
|---|---|---|
| [Claude Code](https://code.claude.com/docs/en/skills) | `~/.claude/skills/` | `python install.py claude` |
| [Codex](https://learn.chatgpt.com/docs/build-skills)、[Gemini CLI](https://geminicli.com/docs/cli/skills/)、[Copilot CLI](https://docs.github.com/en/copilot/how-tos/copilot-cli/customize-copilot/add-skills)、[OpenCode](https://opencode.ai/docs/skills/) | `~/.agents/skills/` | `python install.py shared` |
| [VS Code 中的 GitHub Copilot](https://code.visualstudio.com/docs/agents/reference/agent-skills-reference) | `~/.copilot/skills/` | `python install.py copilot` |
| [Cursor](https://cursor.com/docs/context/skills) | `~/.cursor/skills/` | `python install.py cursor` |

用 `python install.py claude shared` 可以一次安装到多个位置。若只想为某个项目安装，请在该项目的根目录下运行命令，在命令末尾加上 `--project .`，并使用 `install.py` 的完整路径。按上表顺序，各自的项目级目录为 `.claude/skills/`、`.agents/skills/`、`.github/skills/` 和 `.cursor/skills/`。如果已有副本的内容不同，安装程序会保留原文件。若智能体已从其他位置加载 `prop-maker`，请更新那份副本，避免重复安装。

**Claude 网页版和 Cowork** 用户可将[技能 ZIP 包](https://github.com/Zoro1202/Prop-Maker/releases/latest/download/prop-maker.zip)上传至 [Claude 技能设置](https://claude.ai/customize/skills/yours)。按照[上传格式要求](https://support.claude.com/en/articles/12512198-how-to-create-custom-skills)，压缩包的顶层应只有一个技能文件夹。要在远程会话中完整导出模型，远程环境本身需要能运行 Blender。

## 向智能体提出请求

新建会话后，在 Claude Code 中输入 `/prop-maker`，在 Codex 中输入 `$prop-maker`，也可以直接在请求中提及 Prop-Maker。在 Gemini CLI 中，输入 `/skills list` 可查看可用技能。如果智能体只支持文件访问，请让它读取 [SKILL.md](prop-maker/SKILL.md)，并保持配套文件夹的相对位置不变。

```text
请用 Prop-Maker 为印刷工坊制作一辆活字推车和一个油墨柜。
推车由一个车身和四个能独立旋转的车轮组成。
两侧把手的长度要一致，四个车轮的接地点要在同一高度。
两个道具共用一张 4K 纹理图集，并展示它们在场景中的摆放效果。
```

请说明道具尺寸、安装面、活动部件和常用的相机距离。智能体会用你的语言回复。示例模型目录默认以英语显示。在 Blender 导出命令中添加 `--lang ko` 即可生成韩语版。

## 运行示例

![印刷工坊内的活字推车、油墨柜、电缆卷盘和两盏工作灯](docs/PrintCorner.png)

在仓库根目录下运行以下命令。如果使用解压后的技能包，请进入包含 `prop-maker/` 的目录。每次运行时都要指定一个尚不存在的输出目录。

| 运行环境 | 功能 |
|---|---|
| Python 3.10+ | 验证尺寸和网格连通性，或导出可编辑的 OBJ 模型并用 MTL 保存基本颜色。草模会保留原始面和各部件装配后的位置。 |
| Blender 4.5 LTS / 5.2 LTS / 5.3 | 展开 UV、检查面相交、烘焙 PBR 贴图并导出完整套件。Blender 自带 Python 和 NumPy。 |
| Unity 6 + URP | 可按需生成引用已导出 FBX 和材质的预制体。 |

```sh
python prop-maker/scripts/make.py --validate-only
python prop-maker/scripts/make.py --draft-obj --out ./shape-draft
```

每个 OBJ 文件都应与对应的 MTL 放在同一目录。草模不含 UV、烘焙贴图、轴心元数据和场景布局。用同一份建模脚本在 Blender 中运行即可导出完整套件。

```sh
blender --background --factory-startup -t 4 --python-exit-code 1 --python prop-maker/scripts/make.py -- --out ./example-output --size 4096
```

如果 Blender 不在 `PATH` 中，请使用可执行文件的完整路径。在 PowerShell 中，若路径用引号括起，请在路径前加上 `&`。打开 `example-output/index.html` 即可检查结果。

| 输出 | 内容 |
|---|---|
| `Blender/` | 可编辑的模型集和场景布局 |
| `Models/` | 每个道具单独导出的 FBX 文件，活动部件保留独立轴心 |
| `GLB/` | 内嵌 PBR 纹理的模型集和场景布局 |
| `Textures/` | BaseColor、Normal、ORM 和 Mask 贴图 |
| `UV/` | 共用图集的 UV0 展开图，不同网格用不同颜色标识 |
| `Previews/` | 单个模型和场景布局的渲染图 |
| `Manifest.json` | 尺寸、轴心、壳体数量、原始模型和 GLB 的顶点数、接缝、UV 岛及摆放信息 |

每个车轮都有独立的旋转轴心。四个车轮共用同一份网格数据，从轮毂经轮辋到轮胎，整个截面连续相接。

## 风冷水平对置六缸发动机

左右两侧各有三个气缸。从曲轴箱法兰开始，边线穿过每个气缸的八片散热片，一直延伸到缸盖。点火线穿过燃油导轨上的固定夹。每侧下方的三根排气管汇入同一根集管。

| 原始网格边线 | 飞轮侧视图 |
|---|---|
| ![冷却风扇、皮带和气缸的原始布线](docs/BoxerWire.jpg) | ![背面的燃油管路和飞轮法兰](docs/BoxerRear.jpg) |

<details>
<summary>气缸局部放大图与同角度线框图</summary>

| 材质效果 | 布线 |
|---|---|
| ![散热片前方的油管和正时盖](docs/BoxerDetail.jpg) | ![同角度下油管与气缸的边线](docs/BoxerLoops.jpg) |

</details>

这是一个静态外观模型，风扇和皮带轮也固定在机体上。在离线图库中选择 **Loop transition → BoxerSix** 可查看 UV 接缝。以下命令会生成模型和中性光照下的预览图。本页展示的图片采用摄影棚布光。

```sh
python prop-maker/scripts/make.py --recipe prop-maker/assets/boxer_six.py --validate-only
blender --background --factory-startup -t 4 --python-exit-code 1 --python prop-maker/scripts/make.py -- --recipe prop-maker/assets/boxer_six.py --out ./boxer-six --size 4096
blender --background --disable-autoexec ./boxer-six/Blender/boxer-six.blend --python-exit-code 1 --python prop-maker/scripts/check_blend.py -- --collection BoxerSix --body BoxerSix
```

## 电缆卷盘的轮廓与布线

![关闭纹理后，从正面、斜侧面和侧面观察电缆卷盘](docs/ReelShape.png)

上图以相同比例展示了[电缆卷盘](prop-maker/assets/printshop_reel.py)的三个视角。正面可以看清电缆从哪里引出，侧面则能看到电缆在卷筒上方绕过三次，以及各圈之间的间隙。电缆本身由网格建模，沉头螺钉和浅环槽用法线贴图表现。

| 原来的出线位置 | 连续绕制的电缆 | 应用 4K 材质后的效果 |
|---|---|---|
| ![从卷筒侧面突出的电缆](docs/ReelBefore.png) | ![沿电缆延伸的四边面布线，红线表示 UV 接缝](docs/ReelAfter.png) | ![制作完成的壁挂式电缆卷盘](docs/CordReel.png) |
| 662 个三角面 · 333 个原始顶点 | 1,332 个三角面 · 668 个原始顶点 | 1 个闭合壳体 · 14 个 UV 岛 |

电缆沿卷轴从后向前缠绕。垂下的线段沿最后一圈的切线方向引出，与最后一圈共用截面上的 8 个顶点。卷筒和电缆在相同的角度位置分段。多出的边在平整的安装板表面收束，因此倒角处的每圈外轮廓只需保留 8 个角点。

模型目录按部件对比原始模型和 GLB 的顶点数。导出时，顶点会在 UV 接缝和法线不连续处拆分，卷盘的顶点数因此从 668 增至 973。推车的四个车轮在表中各占一行，在 GLB 中共用同一份网格数据。

## 活动部件和布线

如果道具可能包含活动部件，而需求中没有说明用途，智能体会在建模前询问。请说明需要静态模型、为活动部件单独设置轴心，还是需要动画。内置导出工具会保留轴心并将关节信息写入清单。动画需要另外制作。

| 静态水平对置六缸发动机 | 单个气缸的剖面 |
|---|---|
| ![静态水平对置六缸发动机](docs/FlatSix.png) | ![单个气缸的剖面](docs/FinSection.png) |
| 皮带轮、36 片散热片和机体连成一个封闭的壳体。 | 橙线标出穿过 6 片散热片的剖面轮廓，青线标出与曲轴箱相接的位置。 |

[发动机建模脚本](prop-maker/assets/flat_six.py)在平坦的法兰面上将 4 条边过渡到 8 条边。由 8 个顶点构成的截面从散热片根部延伸至外缘，再回到下一片的根部。轴承与皮带轮共用 16 个顶点。整个模型有 2,600 个原始顶点和 5,196 个三角形。

```sh
python prop-maker/scripts/make.py --recipe prop-maker/assets/flat_six.py --validate-only
blender --background --factory-startup -t 4 --python-exit-code 1 --python prop-maker/scripts/make.py -- --recipe prop-maker/assets/flat_six.py --out ./flat-six --size 4096
```

在 Blender 中直接制作的模型可用[网格检查工具](prop-maker/scripts/check_blend.py)逐件检查。只在 `--moving` 后列出需要独立运动的对象。工具会检查当前姿态。

```sh
blender --background --disable-autoexec ./flat-six/Blender/flat-six.blend --python-exit-code 1 --python prop-maker/scripts/check_blend.py -- --collection FlatSix --body FlatSix
```

## 可复用的网格模式

从[网格模式库](prop-maker/references/patterns.md)选择结构，再按参考图调整尺寸。模式包括拱形通道、阶梯式屋顶、矩形截面、绕线、散热片和不同顶点数之间的环线过渡。内凹的窗框和凸出的抽屉把手使用相同的矩形截面模式。

| [ArchedOpening](prop-maker/assets/portal.py) | [panel_profile](prop-maker/assets/sash.py) | [roof_courses](prop-maker/assets/canopy.py) |
| --- | --- | --- |
| ![拱形通道与平开门](docs/PortalOpen.png) | ![内凹的固定窗](docs/Sash.png) | ![六排石板瓦](docs/Canopy.png) |
| 284 个顶点 · 564 个三角形 | 92 个顶点 · 180 个三角形 | 38 个顶点 · 72 个三角形 |

在重复细节之前，用与参考图相同的视角对比白模。以下示例在门板上取九个点检测通道，并将门向外每次旋转一度，检查是否接触墙体。请根据模型调整局部轴、检测深度、转轴和角度。

在本地打开 `patterns.html` 即可旋转网格，切换颜色、边线和 UV 接缝视图，并比较尺寸变化。每个版本都附带可用的 Python 代码。添加 `--lang ko` 可默认使用韩语。

```sh
python prop-maker/scripts/patterns.py --list
python prop-maker/scripts/patterns.py --show panel_profile
python prop-maker/scripts/patterns.py --gallery ./patterns.html
python prop-maker/scripts/make.py --recipe prop-maker/assets/canopy.py --validate-only
blender --background --factory-startup -t 4 --python-exit-code 1 --python prop-maker/scripts/make.py -- --recipe prop-maker/assets/portal.py --out ./portal --size 2048
blender --background --disable-autoexec ./portal/Blender/portal.blend --python-exit-code 1 --python prop-maker/scripts/check_blend.py -- --body Portal_Body --moving Portal_Leaf --opening Portal_Leaf Y .5 --swing Portal_Leaf Z -90
```

## 静态道具的 UV

两种 UV 模式都要求每个刚性部件形成一个闭合壳体。默认沿接缝展开 UV，检测翻转和重叠后，将颜色和法线转移到 UV0。要复用旧版平铺纹理，请设置 `unwrap=False`。Blender 文件内嵌 BaseColor、Normal 和 ORM 贴图。

![印刷工坊共用图集中的 UV 岛](docs/Workshop.svg)

五个道具共用一张 4K 图集。车轮只在图集中出现一次。可从模型目录打开 UV 展开图，检查接缝数量和 UV 岛间距。

```text
请用 Prop-Maker 制作壁挂式电缆卷盘，整个模型由一个闭合壳体构成。
让电缆的循环边沿最后一圈延伸到自由端，将浅槽和螺钉烘焙到法线贴图中。
展示关闭纹理后的正面、斜侧面和侧面视图，再用同一视角对比修改前后的线框和顶点数。
```

## 制作其他道具

将[建模指南](prop-maker/references/authoring.md)中的展示架示例保存为 `my_props.py`。在 `build()` 中定义调色板、网格、部件和摆放位置。[印刷工坊建模脚本](prop-maker/assets/printshop.py)展示了更复杂的形体。`--recipe` 会执行 Python 代码，请在运行前检查脚本内容。

```sh
python prop-maker/scripts/make.py --recipe ./my_props.py --validate-only
blender --background --factory-startup -t 4 --python-exit-code 1 --python prop-maker/scripts/make.py -- --recipe ./my_props.py --out ./my-output --size 2048
```

图集支持 1024、2048 和 4096 三种分辨率。加上 `--skip-render` 可跳过预览图渲染。外部 PBR 贴图、做旧和表面凹凸效果的制作方法请参阅[材质指南](prop-maker/references/materials.md)。

使用 [Unity URP](prop-maker/references/unity.md) 时，将[导入工具](prop-maker/assets/Editor/PropMakerImporter.cs)复制到 `Assets/Editor`。选择 **Tools → Prop Maker → Import Folder...**，再选中包含 `Manifest.json` 的文件夹。布局预制体会出现在 `Assets/PropMaker/<slug>/Layouts`。请在自己的场景中设置游戏逻辑、碰撞体和摆放位置。

## 许可证

[MIT 许可证](LICENSE) · Copyright (c) 2026 Zoro1202
