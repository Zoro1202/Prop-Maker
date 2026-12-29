# Prop-Maker

Blender로 게임용 3D 소품을 제작하는 Codex 스킬입니다. 소품의 치수와 회전축을 코드로 정의하고, 공용 PBR 아틀라스와 배치 예시를 함께 만듭니다. Unity URP를 사용하면 같은 FBX와 재질을 참조하는 프리팹을 생성할 수 있습니다.

![인쇄 공방의 카트, 잉크 서랍장, 전선 릴, 작업등, 천장등을 배치한 예제](docs/PrintCorner.png)

## 시작하기

[저장소 ZIP](https://github.com/Zoro1202/Prop-Maker/archive/refs/heads/main.zip)을 풀고 **안쪽의 `prop-maker` 폴더**를 Codex 스킬 디렉터리에 복사합니다. 기본 설치 결과는 `~/.codex/skills/prop-maker/SKILL.md`입니다. `CODEX_HOME`을 별도로 설정했다면 해당 위치의 `skills` 폴더를 사용합니다. 설치 후 새 세션에서 호출합니다.

```text
$prop-maker 인쇄 공방에 쓸 카트와 잉크 서랍장을 만들어 주세요.
카트는 몸통 하나와 독립적으로 회전하는 바퀴 네 개로 구성하고
손잡이 양쪽 길이와 바퀴 접지 높이를 맞춰 주세요.
두 소품의 4K 재질을 공유하고 배치 예시도 보여 주세요.
```

소품을 새로 만들 때는 용도와 실제 크기, 설치면, 따로 움직일 부품, 카메라 거리를 알려주면 설계에 도움이 됩니다.

## 예제 실행

Blender 4.5 LTS에서 확인했습니다. 예제 생성에는 Blender에 포함된 Python과 NumPy를 사용합니다. 저장소 루트에서 다음 명령을 실행합니다. 출력 경로에는 **아직 존재하지 않는 폴더**를 지정합니다.

```sh
blender --background --factory-startup -t 4 --python-exit-code 1 --python prop-maker/scripts/make.py -- --out ./example-output --size 4096
```

Blender가 PATH에 없으면 실행 파일 전체 경로를 사용합니다. PowerShell에서는 따옴표로 감싼 경로 앞에 `&`를 붙입니다. 작업이 끝나면 `example-output/index.html`을 브라우저로 열어 모델과 배치를 확인합니다.

| 폴더 | 내용 |
|---|---|
| `Blender/` | 편집 가능한 세트와 배치 합본 |
| `Models/` | 소품별 FBX. 움직이는 부품은 별도 원점을 유지합니다. |
| `GLB/` | PBR 텍스처를 내장한 세트와 배치 |
| `Textures/` | BaseColor, Normal, ORM, Mask |
| `UV/` | 공용 아틀라스의 UV0 전개도. 색상으로 각 메시를 구분합니다. |
| `Previews/` | 소품과 배치별 렌더 |
| `Manifest.json` | 치수, 피벗, 셸 수, 심과 UV 섬, 배치 좌표 |

![단일 메시를 공유하는 바퀴 네 개와 별도 몸통으로 조립한 카트](docs/TypeCart.png)

예제의 운반 카트는 몸통 하나와 네 개의 바퀴로 구성했습니다. 휠과 타이어는 한 단면으로 이어져 있습니다. 각 바퀴에는 독립적인 회전축이 있고 네 바퀴는 같은 메시를 공유합니다.

## 정적 소품의 메시와 UV

| 고정판, 릴, 전선이 분리된 상태 | 연결된 표면과 심 | UV0에 구운 재질 |
|---|---|---|
| ![세 셸이 겹치는 전선 릴](docs/ReelBefore.png) | ![전선 출구까지 연결한 와이어프레임과 빨간색 UV 심](docs/ReelAfter.png) | ![나사 머리, 코일 홈, 덮개의 동심원을 표현한 전선 릴](docs/CordReel.png) |
| 닫힌 셸 3개 · 삼각형 516개 | 닫힌 셸 1개 · 삼각형 662개 | UV 채널 1개 · UV 섬 12개 |

[전선 릴](prop-maker/assets/printshop_reel.py)은 고정판의 원형 경계에서 몸체를 연장하고, 몸체 옆면에 만든 출구의 정점 8개에서 전선을 뽑았습니다. 연결부에 필요한 면이 늘었지만 내부에 마개가 남지 않고, Blender에서 연결 선택으로 전체가 잡힙니다. 빨간 선은 UV를 펼칠 때 자르는 **심**입니다. 얕은 나사 홈과 덮개의 동심원은 노멀 맵으로 표현했습니다.

`Kit(..., unwrap=True)`를 지정하면 고정된 부분은 하나의 닫힌 셸로 검사하고, 따로 움직이는 부품은 각자 검사합니다. Blender에서 심을 따라 펼친 뒤 겹침과 뒤집힘을 확인합니다. 원본 타일의 색과 노멀을 새로운 UV에 옮겨 최종 모델에 UV0 한 채널을 남깁니다.

![공용 아틀라스의 메시별 UV 전개도](docs/Workshop.svg)

위 전개도는 인쇄 공방 소품 5종을 4K 아틀라스 한 장에 배치한 결과입니다. 바퀴 네 개가 같은 메시를 공유하므로 전개도에는 바퀴 하나만 들어갑니다. `index.html`에서 소품별 UV 섬과 심 모서리 수를 확인하고 전개도를 확대해 볼 수 있습니다.

```text
$prop-maker 벽걸이 릴을 하나의 닫힌 메시로 연결하고 심을 넣어 UV를 펼쳐 주세요.
외곽과 전선의 굵기는 유지하고, 얕은 홈과 매립 나사는 노멀 맵에 넣어 주세요.
같은 시점에서 전후 와이어프레임과 삼각형 수를 비교해 주세요.
```

## 다른 소품 제작

[진열대 제작 예제](prop-maker/references/authoring.md)의 `build()`를 포함한 코드를 `my_props.py`로 저장하고 팔레트, 형상, 부품과 배치를 정의합니다. [인쇄 공방](prop-maker/assets/printshop.py)에는 손잡이와 전선 등 복합 형상의 예제가 있습니다. `--recipe`는 Python 파일을 실행하므로 검토한 파일만 사용합니다.

```sh
python prop-maker/scripts/make.py --recipe ./my_props.py --validate-only
blender --background --factory-startup -t 4 --python-exit-code 1 --python prop-maker/scripts/make.py -- --recipe ./my_props.py --out ./my-output --size 2048
```

첫 명령은 일반 Python 3.10 이상에서 형상과 설치면을 점검합니다. 빠르게 모델만 확인할 때는 두 번째 명령 뒤에 `--skip-render`를 붙입니다. 아틀라스 해상도는 1024, 2048, 4096을 지원합니다.

- [치수, 메시와 피벗 설계](prop-maker/references/authoring.md)
- [외부 PBR 타일과 절차 재질, 마모, 노멀 맵](prop-maker/references/materials.md)
- [Unity 6 URP 가져오기](prop-maker/references/unity.md)

Unity에서는 [편집기 임포터](prop-maker/assets/Editor/PropMakerImporter.cs)를 프로젝트의 `Assets/Editor`에 복사합니다. **Tools → Prop Maker → Import Folder...** 메뉴에서 `Manifest.json`이 들어 있는 폴더를 선택합니다. 생성된 프리팹은 `Assets/PropMaker/<slug>/Layouts`에서 확인할 수 있습니다.

팔레트의 원본 재질을 바꾸면 다시 내보낼 때 같은 재질을 사용한 면들이 함께 갱신됩니다. 마모도는 표면 무늬로 생성됩니다. 게임 플레이 동작, 충돌체와 씬 배치는 개별 프로젝트에서 설정합니다.
