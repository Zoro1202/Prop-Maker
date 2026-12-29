# Prop-Maker · AI 에이전트를 위한 3D 에셋 제작

[English](README.md) · [한국어](README.ko.md) · [日本語](README.ja.md) · [简体中文](README.zh-CN.md) · [Español](README.es.md)

[![공랭식 박서 엔진, 전선 릴, 수레의 렌더와 원본 메시를 보여 주는 20초 데모](docs/demo.gif)](https://zoro1202.github.io/Prop-Maker/?lang=ko)

**[3D 갤러리 열기](https://zoro1202.github.io/Prop-Maker/?lang=ko)** · **[스킬 ZIP 다운로드](https://github.com/Zoro1202/Prop-Maker/releases/latest/download/prop-maker.zip)** · [전체 소스](https://github.com/Zoro1202/Prop-Maker/archive/refs/heads/main.zip) · [스킬 지침](prop-maker/SKILL.md)

Prop-Maker는 Blender에서 편집 가능한 게임 소품을 만드는 [에이전트 스킬](https://agentskills.io/specification)입니다. Claude Code, Codex 등 에이전트 스킬을 지원하는 도구에서 사용할 수 있습니다. 포함된 Python 예제는 터미널에서도 직접 실행할 수 있습니다.

## 프롬프트 예시와 제작 결과

**사용하는 AI 모델에 따라 결과물의 품질이 달라질 수 있습니다.** 특히 소형 모델이나 복잡한 지시를 따르는 데 약한 모델은 비율을 잘못 잡거나 엣지 흐름과 가동부 분리를 놓칠 수 있습니다. 아래 이미지는 제작 코드를 검토하고 다듬은 결과로, 한 번의 요청만으로 같은 품질이 나오지 않을 수 있습니다. 복잡한 소품은 세부 묘사에 앞서 기본 형태와 와이어프레임을 확인해 주세요.

| 프롬프트 예시 | Blender 렌더 |
|---|---|
| 공랭식 수평대향 6기통 엔진을 정적 소품으로 만들어 주세요. 냉각팬과 벨트, 풀리를 몸체에 연결하고 실린더마다 방열 핀을 8개씩 넣어 주세요. 양쪽 배기관은 3개씩 하나의 집합관으로 모아 주세요. | ![흡기 나팔 6개와 벨트 구동 냉각팬, 양쪽 배기 집합관이 보이는 공랭식 6기통 박서 엔진](docs/BoxerSix.jpg) |
| 인쇄소용 수레를 몸체 하나와 바퀴 네 개로 만들어 주세요. 바퀴마다 회전축을 따로 두고, 양쪽 손잡이 길이를 맞춰 주세요. 바퀴 네 개가 모두 바닥에 닿아야 합니다. | ![바퀴 네 개가 독립적으로 회전하는 수레](docs/TypeCart.png) |

[**BoxerSix**](prop-maker/assets/boxer_six.py) · 연결된 메시 1개 · 원본 정점 23,260개 · 삼각형 46,668개 · 4K PBR 아틀라스 1세트

## 설치

아래 표에서 사용하는 에이전트를 찾아 해당 폴더에 **스킬 ZIP**을 풀어 주세요. 그 안에 `prop-maker/SKILL.md`가 있으면 됩니다. 전체 소스를 받았다면 저장소 루트에서 Python 3.10 이상으로 표의 명령을 실행해도 됩니다.

| 에이전트 | 개인 스킬 폴더 | 소스에서 설치 |
|---|---|---|
| [Claude Code](https://code.claude.com/docs/en/skills) | `~/.claude/skills/` | `python install.py claude` |
| [Codex](https://learn.chatgpt.com/docs/build-skills), [Gemini CLI](https://geminicli.com/docs/cli/skills/), [Copilot CLI](https://docs.github.com/en/copilot/how-tos/copilot-cli/customize-copilot/add-skills), [OpenCode](https://opencode.ai/docs/skills/) | `~/.agents/skills/` | `python install.py shared` |
| [VS Code의 GitHub Copilot](https://code.visualstudio.com/docs/agents/reference/agent-skills-reference) | `~/.copilot/skills/` | `python install.py copilot` |
| [Cursor](https://cursor.com/docs/context/skills) | `~/.cursor/skills/` | `python install.py cursor` |

`python install.py claude shared`처럼 여러 위치에 한 번에 설치할 수 있습니다. 한 프로젝트에서만 쓰려면 그 프로젝트의 루트에서 명령 끝에 `--project .`을 붙이고 `install.py`의 전체 경로를 지정합니다. 프로젝트 설치 위치는 표 순서대로 `.claude/skills/`, `.agents/skills/`, `.github/skills/`, `.cursor/skills/`입니다. 설치 프로그램은 기존 파일의 내용이 다르면 덮어쓰지 않습니다. 이미 에이전트가 다른 경로의 `prop-maker`를 인식한다면 그 사본을 갱신해 중복을 피하세요.

**Claude 웹과 Cowork**에서는 [스킬 ZIP](https://github.com/Zoro1202/Prop-Maker/releases/latest/download/prop-maker.zip)을 [Claude 스킬 설정](https://claude.ai/customize/skills/yours)에 업로드합니다. [업로드 규격](https://support.claude.com/en/articles/12512198-how-to-create-custom-skills)에 맞춰 ZIP 최상위에는 스킬 폴더 하나만 들어 있습니다. 원격 세션에서 완성본을 출력하려면 그 세션에서 Blender를 실행할 수 있어야 합니다.

## 에이전트에 요청하기

새 세션에서 Claude Code는 `/prop-maker`, Codex는 `$prop-maker`로 호출합니다. 요청문에 Prop-Maker를 직접 적어도 됩니다. Gemini CLI에서는 `/skills list`로 설치 여부를 확인합니다. 파일을 읽을 수 있는 에이전트에는 [SKILL.md](prop-maker/SKILL.md)의 위치를 알려주고 함께 제공된 폴더 구조를 유지하세요.

```text
Prop-Maker로 인쇄 공방에 쓸 활자 운반 카트와 잉크 서랍장을 만들어 주세요.
카트는 몸통 하나와 독립적으로 회전하는 바퀴 네 개로 구성해 주세요.
손잡이 양쪽 길이와 바퀴의 접지 높이를 맞춰 주세요.
두 소품이 4K 아틀라스를 공유하도록 하고, 공방에 배치한 예시도 보여 주세요.
```

치수, 설치면, 움직이는 부품, 평소 카메라와의 거리를 알려 주세요. 에이전트는 사용자의 언어로 답변합니다. 예제 도감은 기본적으로 영어로 표시되며 Blender 내보내기 명령에 `--lang ko`를 붙이면 한국어로 생성됩니다.

## 예제 실행

![활자 운반 카트, 잉크 서랍장, 전선 릴과 작업등 두 종류를 배치한 인쇄 공방](docs/PrintCorner.png)

저장소 루트에서 아래 명령을 실행합니다. 스킬 ZIP을 받았다면 `prop-maker/`의 상위 폴더에서 시작합니다. 출력 경로는 실행할 때마다 새 폴더로 지정합니다.

| 실행 환경 | 결과 |
|---|---|
| Python 3.10 이상 | 치수와 연결 상태를 검증하거나, 원본 면과 조립 위치를 유지한 편집용 OBJ 및 기본색 MTL을 만듭니다. |
| Blender 4.5 LTS / 5.2 LTS / 5.3 | UV를 펼치고 면의 관통을 검사한 뒤 PBR 맵을 베이크해 완성본을 내보냅니다. Blender에 포함된 Python과 NumPy를 사용합니다. |
| Unity 6 URP | 필요하면 FBX와 재질을 참조하는 프리팹을 만듭니다. |

```sh
python prop-maker/scripts/make.py --validate-only
python prop-maker/scripts/make.py --draft-obj --out ./shape-draft
```

각 OBJ와 같은 이름의 MTL을 같은 폴더에 두세요. 시안에는 UV, 베이크한 텍스처, 회전축 정보와 배치 예시가 포함되지 않습니다. Blender에서 같은 제작 파일을 실행하면 완성본을 만들 수 있습니다.

```sh
blender --background --factory-startup -t 4 --python-exit-code 1 --python prop-maker/scripts/make.py -- --out ./example-output --size 4096
```

Blender가 `PATH`에 없으면 실행 파일의 전체 경로를 사용합니다. PowerShell에서는 따옴표로 감싼 실행 파일 경로 앞에 `&`를 붙입니다. 작업이 끝나면 `example-output/index.html`에서 결과를 확인합니다.

| 출력 | 내용 |
|---|---|
| `Blender/` | 편집 가능한 소품 세트와 배치 합본 |
| `Models/` | 가동 부품의 독립적인 회전축을 유지한 소품별 FBX |
| `GLB/` | PBR 텍스처를 내장한 세트와 배치 |
| `Textures/` | BaseColor, Normal, ORM, Mask |
| `UV/` | 공용 아틀라스의 UV0 전개도. 색상으로 각 메시를 구분합니다. |
| `Previews/` | 소품과 배치별 렌더 |
| `Manifest.json` | 치수, 피벗, 셸 수, 원본과 GLB의 정점 수, 심과 UV 섬, 배치 좌표 |

각 바퀴는 독립적인 회전축을 갖습니다. 허브와 림, 타이어를 연속된 단면으로 연결한 메시 하나를 바퀴 네 개가 공유합니다.

## 공랭식 6기통 박서 엔진

좌우에 실린더가 세 개씩 마주 봅니다. 크랭크케이스의 플랜지에서 시작한 엣지는 실린더마다 방열핀 여덟 장을 거쳐 헤드까지 이어집니다. 점화선은 연료 레일 위의 고정 클립을 통과합니다. 양쪽 실린더 뱅크 아래에서는 배기관 세 개가 하나의 집합관으로 합쳐집니다.

| 원본 엣지 | 플라이휠 쪽에서 본 모습 |
|---|---|
| ![냉각팬과 벨트, 실린더를 따라 이어지는 원본 엣지](docs/BoxerWire.jpg) | ![후면의 연료 배관과 플라이휠 플랜지](docs/BoxerRear.jpg) |

<details>
<summary>실린더 확대 렌더와 같은 위치의 와이어프레임</summary>

| 재질 적용 | 엣지 흐름 |
|---|---|
| ![방열핀 앞을 지나는 오일 배관과 타이밍 커버](docs/BoxerDetail.jpg) | ![같은 위치에서 본 배관과 실린더의 엣지](docs/BoxerLoops.jpg) |

</details>

외형을 재현한 정적 소품으로, 팬과 풀리도 본체에 고정되어 있습니다. 오프라인 갤러리에서 **엣지 루프 전환 → BoxerSix**를 선택하면 UV 심을 확인할 수 있습니다. 아래 명령은 모델과 기본 조명의 미리보기를 생성합니다. 이 페이지의 이미지는 스튜디오 조명으로 렌더링했습니다.

```sh
python prop-maker/scripts/make.py --recipe prop-maker/assets/boxer_six.py --validate-only
blender --background --factory-startup -t 4 --python-exit-code 1 --python prop-maker/scripts/make.py -- --recipe prop-maker/assets/boxer_six.py --out ./boxer-six --size 4096
blender --background --disable-autoexec ./boxer-six/Blender/boxer-six.blend --python-exit-code 1 --python prop-maker/scripts/check_blend.py -- --collection BoxerSix --body BoxerSix
```

## 전선 릴의 3D 실루엣과 엣지 흐름

![재질을 끈 전선 릴의 정면, 사선, 측면](docs/ReelShape.png)

[전선 릴](prop-maker/assets/printshop_reel.py)을 같은 배율로 세 방향에서 본 모습입니다. 정면에서는 전선이 풀리기 시작하는 지점이 보입니다. 측면에서는 드럼 위를 세 번 지나는 전선과 가닥 사이의 틈이 구분됩니다. 감긴 전선은 메시로 만들고 매립 나사와 덮개의 얕은 동심원은 노멀 맵으로 표현했습니다.

| 이전 모델의 전선 출구 | 감긴 전선의 엣지 루프 | 4K 재질을 적용한 결과 |
|---|---|---|
| ![원통 옆면에서 튀어나온 전선](docs/ReelBefore.png) | ![전선을 따라 이어지는 사각 면과 빨간색 UV 심](docs/ReelAfter.png) | ![완성한 벽걸이 전선 릴](docs/CordReel.png) |
| 삼각형 662개 · 원본 정점 333개 | 삼각형 1,332개 · 원본 정점 668개 | 닫힌 셸 1개 · UV 섬 14개 |

전선은 축 뒤쪽에서 앞쪽으로 감깁니다. 늘어진 구간은 마지막 감김과 단면 정점 8개를 공유하며 접선 방향으로 풀립니다. 드럼과 전선의 분할 위치를 맞추고, 여분의 엣지는 고정판의 평평한 면에서 정리했습니다. 고정판의 바깥 테두리에는 모서리를 만드는 정점 8개만 남습니다.

도감에서 부품별로 원본과 GLB의 정점 수를 비교할 수 있습니다. 예제 릴은 원본 정점 668개가 UV와 노멀 경계에서 나뉘어 GLB에 973개로 저장됩니다. 반복한 바퀴는 각 행에 표시되며 GLB에서 메시 하나를 공유합니다.

## 가동 여부와 엣지 흐름

움직일 수 있는 부품이 있는데 용도가 명확하지 않으면 에이전트가 제작 전에 먼저 묻습니다. 고정형인지, 가동부에 피벗만 필요한지, 동작 애니메이션까지 필요한지 알려 주세요. 기본 제작 도구는 피벗을 유지하고 가동부 정보를 명세에 기록합니다. 애니메이션은 별도로 제작합니다.

| 고정형 수평대향 6기통 엔진 | 실린더 한 개의 단면 |
|---|---|
| ![고정형 수평대향 6기통 엔진](docs/FlatSix.png) | ![실린더 한 개의 단면](docs/FinSection.png) |
| 풀리와 방열핀 36개가 몸통과 하나의 닫힌 셸을 이룹니다. | 주황색은 방열핀 6개를 지나는 절단선이고 청록색은 케이스와의 접합부입니다. |

[엔진 제작 파일](prop-maker/assets/flat_six.py)에서는 평평한 플랜지에서 엣지 4개를 8개로 늘립니다. 정점 8개로 만든 단면이 각 핀의 뿌리부터 끝단을 거쳐 다음 핀까지 이어집니다. 풀리와 베어링은 정점 16개를 공유합니다. 전체 원본 정점은 2,600개, 삼각형은 5,196개입니다.

```sh
python prop-maker/scripts/make.py --recipe prop-maker/assets/flat_six.py --validate-only
blender --background --factory-startup -t 4 --python-exit-code 1 --python prop-maker/scripts/make.py -- --recipe prop-maker/assets/flat_six.py --out ./flat-six --size 4096
```

Blender에서 직접 만든 파일은 [메시 검사기](prop-maker/scripts/check_blend.py)로 소품 하나씩 확인할 수 있습니다. 따로 움직이기로 정한 오브젝트만 `--moving` 뒤에 적습니다. 검사는 현재 자세를 기준으로 합니다.

```sh
blender --background --disable-autoexec ./flat-six/Blender/flat-six.blend --python-exit-code 1 --python prop-maker/scripts/check_blend.py -- --collection FlatSix --body FlatSix
```

## 메시 패턴 라이브러리

[패턴 사용법](prop-maker/references/patterns.md)에서 필요한 구조를 골라 레퍼런스의 치수에 맞춥니다. 아치형 통로, 계단식 지붕, 사각 단면, 전선 감기, 방열핀, 엣지 수가 다른 두 단면의 연결을 지원합니다. 안으로 들어간 창틀과 밖으로 돌출된 서랍 손잡이에는 같은 사각 단면 패턴을 씁니다.

| [ArchedOpening](prop-maker/assets/portal.py) | [panel_profile](prop-maker/assets/sash.py) | [roof_courses](prop-maker/assets/canopy.py) |
| --- | --- | --- |
| ![아치형 통로와 여닫이문](docs/PortalOpen.png) | ![안으로 들어간 고정창](docs/Sash.png) | ![슬레이트 지붕 6단](docs/Canopy.png) |
| 정점 284개 · 삼각형 564개 | 정점 92개 · 삼각형 180개 | 정점 38개 · 삼각형 72개 |

반복 디테일을 넣기 전에 무채색 모델과 레퍼런스를 같은 각도에서 비교합니다. 아래 예제는 문 뒤의 9곳을 검사하고 문짝을 바깥으로 1도씩 돌려 벽과 닿는지 확인합니다. 다른 모델에서는 문짝의 로컬 축, 검사 깊이, 회전축과 각도를 맞춰 주세요.

`patterns.html`을 열면 모델을 회전하면서 색상, 엣지, UV 심을 바꿔 볼 수 있습니다. 치수를 선택하면 해당 모델의 정점 수와 제작 코드가 표시됩니다. 처음부터 한국어로 열려면 갤러리 생성 명령에 `--lang ko`를 붙이세요.

```sh
python prop-maker/scripts/patterns.py --list
python prop-maker/scripts/patterns.py --show panel_profile
python prop-maker/scripts/patterns.py --gallery ./patterns.html
python prop-maker/scripts/make.py --recipe prop-maker/assets/canopy.py --validate-only
blender --background --factory-startup -t 4 --python-exit-code 1 --python prop-maker/scripts/make.py -- --recipe prop-maker/assets/portal.py --out ./portal --size 2048
blender --background --disable-autoexec ./portal/Blender/portal.blend --python-exit-code 1 --python prop-maker/scripts/check_blend.py -- --body Portal_Body --moving Portal_Leaf --opening Portal_Leaf Y .5 --swing Portal_Leaf Z -90
```

## 정적 소품의 UV

UV 방식에 관계없이 함께 움직이는 각 부품은 하나의 닫힌 셸이어야 합니다. 기본값은 심을 따라 UV를 펼치고 UV 섬의 뒤집힘과 겹침을 검사한 뒤 색상과 노멀을 UV0로 옮깁니다. 기존 타일을 반복하려면 `unwrap=False`를 지정합니다. Blender 파일에는 BaseColor, Normal, ORM 텍스처가 내장됩니다.

![인쇄 공방의 공용 아틀라스에 배치한 UV 섬](docs/Workshop.svg)

소품 다섯 종류가 4K 아틀라스 한 장을 공유합니다. 바퀴는 전개도에 한 번만 들어갑니다. 도감에서 UV 전개도를 열어 심 개수와 섬 사이의 여백을 확인할 수 있습니다.

```text
Prop-Maker로 벽걸이 전선 릴을 하나의 닫힌 셸로 만들어 주세요.
감긴 전선에서 끝단까지 엣지 루프를 이어 주고 얕은 홈과 매립 나사는 노멀 맵에 넣어 주세요.
정면·사선·측면에서 단색 모델을 보여 주고 같은 시점의 전후 와이어프레임과 정점 수를 비교해 주세요.
```

## 다른 소품 제작

[모델링 가이드](prop-maker/references/authoring.md)의 진열대 예제를 `my_props.py`로 저장합니다. `build()` 안에 팔레트, 메시, 부품과 배치를 정의합니다. [인쇄 공방 제작 파일](prop-maker/assets/printshop.py)에는 더 복잡한 형상의 예시가 있습니다. `--recipe`는 Python 코드를 실행하므로 파일 내용을 먼저 확인하세요.

```sh
python prop-maker/scripts/make.py --recipe ./my_props.py --validate-only
blender --background --factory-startup -t 4 --python-exit-code 1 --python prop-maker/scripts/make.py -- --recipe ./my_props.py --out ./my-output --size 2048
```

아틀라스는 1024, 2048, 4096 해상도를 지원합니다. `--skip-render`를 붙이면 미리보기 렌더를 생략합니다. 외부 PBR 맵과 웨더링, 표면 요철은 [재질 가이드](prop-maker/references/materials.md)에서 확인하세요.

[Unity URP](prop-maker/references/unity.md)에서는 [임포터](prop-maker/assets/Editor/PropMakerImporter.cs)를 `Assets/Editor`에 복사합니다. **Tools → Prop Maker → Import Folder...** 메뉴에서 `Manifest.json`이 들어 있는 폴더를 선택합니다. 배치 프리팹은 `Assets/PropMaker/<slug>/Layouts`에 생성됩니다. 게임 동작과 충돌체, 실제 씬 배치는 프로젝트에서 설정합니다.

## 라이선스

[MIT 라이선스](LICENSE) · Copyright (c) 2026 Zoro1202
