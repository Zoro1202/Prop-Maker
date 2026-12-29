# 재질 팔레트와 PBR 아틀라스

같은 재질을 쓰는 프랍을 한 패밀리로 묶습니다. 각 표면에 짧은 고유 이름을 붙이고, 메시에서 지정한 표면 이름과 팔레트의 키를 일치시킵니다. 같은 표면을 여러 부품에 사용해도 아틀라스에는 한 칸만 할당합니다.

## 기본 사용법

Blender 4.5에 포함된 Python과 NumPy를 사용합니다. 아래 예제는 `scripts`가 Python 모듈 검색 경로에 들어 있는 상태에서 실행합니다. 절차적 재질에는 별도 원본 이미지가 필요하지 않습니다.

```python
from pathlib import Path
import atlas

palette = {
    "enamel": {"color": "#BB653D", "kind": "paint", "rough": 0.43, "wear": 0.11},
    "hub":    {"color": "#949DAD", "kind": "metal", "rough": 0.31},
    "grip":   {"color": "#333239", "kind": "rubber", "relief": 0.65},
    "ash":    {"color": "#AB835F", "kind": "wood"},
}
size = 2048
rects = atlas.bake("Workshop", palette, Path("out"), size=size, seed=37)
```

`out/Textures`에 `Workshop_BaseColor.png`, `Workshop_Normal.png`, `Workshop_ORM.png`, `Workshop_Mask.png`가 생깁니다. 같은 패밀리 이름과 폴더로 다시 실행하면 네 파일을 교체합니다. 서로 다른 결과를 보관하려면 패밀리 이름이나 출력 폴더를 바꿉니다.

## 표면과 기본값

`color`는 필수이며 sRGB 기준의 여섯 자리 `#RRGGBB` 문자열입니다. `kind`를 생략하면 `paint`를 사용합니다. 표의 수치는 해당 값을 직접 지정하지 않았을 때 적용합니다.

| kind | 무늬 | metal | rough | wear |
| --- | --- | ---: | ---: | ---: |
| `paint` | 미세한 도막 요철과 군데군데 드러난 밑칠 | 0.04 | 0.45 | 0.13 |
| `metal` | U 방향으로 연마한 결, 부분적인 산화 흔적 | 0.92 | 0.34 | 0.11 |
| `wood` | U 방향 나뭇결과 옹이 | 0 | 0.61 | 0.10 |
| `rubber` | 무광 표면의 작은 기공 | 0 | 0.76 | 0.06 |
| `stone` | 입자와 광물 반점, 가는 균열 | 0 | 0.82 | 0.10 |
| `glass` | 약한 얼룩과 잔흠집 | 0 | 0.13 | 0.02 |
| `fabric` | 가로실과 세로실이 교차하는 직조 무늬 | 0 | 0.81 | 0.07 |
| `leaf` | V 방향의 중심 잎맥과 양옆의 곁맥 | 0 | 0.49 | 0.05 |
| `plastic` | 사출 표면의 고운 요철 | 0 | 0.39 | 0.07 |

- `metal`과 `rough`는 0~1 범위에서 기본 금속성과 거칠기를 정합니다. 수치가 클수록 각각 금속성이 강해지고 반사상이 흐려집니다.
- `wear`는 0~1 범위에서 마모 강도를 정합니다. 0이면 마모 채널이 검게 나오며 고유한 나뭇결이나 직조 무늬는 유지됩니다. 마모는 타일 안에 분포하므로 특정 메시의 모서리나 접촉면을 추적하지 않습니다.
- `relief`는 0~2 범위에서 노멀의 기울기를 조절하며 기본값은 1입니다. 0이면 평면 노멀 `(128, 128, 255)`가 됩니다. 메시의 실루엣은 그대로입니다.
- `seed`는 정수입니다. 패밀리 내 표면 이름과 시드가 무늬를 결정합니다. 팔레트 항목을 다시 정렬해도 같은 크기와 입력에서는 결과가 유지됩니다.

## 전용 타일과 요철

예를 들어 금속판의 평평한 전면에는 매립 나사와 동심원을 넣고, 옆면과 모서리는 기본 도장으로 남길 수 있습니다. 다음 제작 파일은 모서리를 10mm 깎은 너비 600mm, 높이 400mm의 판을 만듭니다. 전면의 실제 너비는 580mm, 높이는 380mm입니다.

```python
from geometry import Kit


def build():
    kit = Kit("panel", "도장 패널")
    paint = dict(kind="paint", color="#235269", rough=.44)
    face = dict(paint, span=(.58,.38), details=[
        dict(kind="screw", center=(-.25,.15), radius=.018, height=.002,
             angle=30, color="#BDC8C4", metal=.82, rough=.37),
        dict(kind="ring", radius=.125, width=.012, height=-.002),
        dict(kind="strip", center=(.15,-.15), size=(.18,.026),
             bevel=.003, height=.0007, color="#EAE6C9"),
    ])
    kit.palette("Panel", {"paint": paint, "face": face})
    p = kit.prop("Plaque", "금속판", "Panel", mount="wall")
    p.box((0,.20,-.02), (.60,.40,.04), "paint", b=.01, face_mats={"-Z":"face"})
    return kit
```

`span`은 UV 한 칸에 대응하는 실제 너비와 높이입니다. 길이 단위는 미터입니다. `center=(0,0)`은 타일의 중앙이고 +U는 오른쪽, +V는 위쪽입니다. 위치나 크기가 다른 면과 이 타일을 공유하면 같은 요철이 반복되거나 늘어납니다. 원통의 옆면은 `span=(2 * pi * 반지름, 축방향_길이)`, 원형 끝면은 `span=(지름, 지름)`을 기준으로 삼습니다.

| `kind` | 필드 | 효과 |
|---|---|---|
| `line` | `along="u"` 또는 `"v"`, `width`, `offset=0` | 타일을 가로지르는 띠입니다. `along="u"`이면 V 방향의 위치가 `offset`입니다. |
| `ring` | `radius`, `width`, `center` | 중심선의 반지름과 전체 폭을 적용한 원형 홈이나 돌기입니다. |
| `screw` | `radius`, `angle=0`, `center` | 매립 나사 머리와 일자 홈입니다. 각도는 U축에서 반시계 방향으로 잰 도 단위입니다. |
| `strip` | `size=(너비,높이)`, `bevel`, `center` | 모서리가 둥근 직사각형입니다. `bevel`의 기본값은 짧은 변의 15%입니다. |

각 항목의 `height`는 필수입니다. 양수는 돌출, 음수는 음각이며 나사 머리에는 양수를 지정합니다. `height=0`인 띠는 색이나 표면 특성만 바꿉니다. 선택 항목인 `color`, `metal`, `rough`를 지정하면 해당 영역의 색, 금속성, 거칠기가 함께 바뀝니다. 겹치는 요철은 높이가 더해지고, 색과 재질은 목록 순으로 적용됩니다.

픽셀 사이의 실제 거리를 기준으로 기울기를 계산해 기존 노멀에 합칩니다. 예를 들어 너비 580mm인 타일의 사용 영역이 992픽셀이라면 폭 3mm의 홈은 약 5픽셀을 차지합니다. 더 낮은 해상도나 먼 거리의 밉맵에서 선이 사라지면 타일의 크기와 홈의 폭을 다시 조정합니다. 형상의 외곽이나 구멍이 필요한 곳은 [단면으로 만듭니다](authoring.md).

## UV 배치

반환값 `rects[name]`은 왼쪽 위가 원점인 픽셀 좌표 `[x, y, w, h]`입니다. `w`와 `h`에는 패딩이 포함되지 않습니다. 표면 이름을 정렬하고 정사각 격자에 앞줄부터 배치합니다. 항목을 추가하거나 이름을 바꾸면 배치가 달라질 수 있으므로 UV도 다시 계산합니다.

| 전체 해상도 | 타일 각 변의 패딩 |
| ---: | ---: |
| 1024 | 4 px |
| 2048 | 8 px |
| 4096 | 16 px |

패딩은 가장자리와 네 모서리의 픽셀을 복제해 채웁니다. 예를 들어 위 예제의 `ash`는 첫 칸을 차지하며, 사용 영역은 `[8, 8, 1008, 1008]`입니다. Blender의 왼쪽 아래 기준 UV를 타일 안쪽 픽셀 중심으로 옮길 때는 다음 식을 사용합니다. 입력 `u, v`는 각각 0~1입니다.

```python
x, y, w, h = rects["ash"]
U = (x + 0.5 + u * (w - 1)) / size
V = 1 - (y + 0.5 + (1 - v) * (h - 1)) / size
```

가늘고 긴 손잡이나 판재에는 결이 길이 방향을 따르도록 UV를 맞춥니다. 타일을 반복할 때는 셰이더에서 로컬 UV의 소수부를 구한 다음 위 식을 적용합니다. 아틀라스 전체를 반복하면 이웃 타일이 나타납니다.

## 출력 채널

모든 PNG는 채널당 8비트입니다. 색상은 sRGB로 읽고 나머지는 Blender에서 `Non-Color`로 불러옵니다.

| 파일 끝 이름 | R | G | B | A |
| --- | --- | --- | --- | --- |
| `BaseColor` | 빨강 | 초록 | 파랑 | 없음 |
| `Normal` | 접선 X | 종법선 Y | 표면 법선 Z | 없음 |
| `ORM` | 주변광 차폐 | 거칠기 | 금속성 | 없음 |
| `Mask` | 금속성 | 주변광 차폐 | 마모 | 매끄러움 |

`Normal`은 OpenGL 방식의 탄젠트 공간 노멀입니다. Blender에서는 Normal Map 노드의 공간을 Tangent로 설정합니다. DirectX 방식만 받는 도구로 옮길 때는 녹색 채널을 한 번 반전합니다.

`Mask`의 A는 `255 - ORM.G`입니다. Blender의 알파 모드는 `Channel Packed`로 설정합니다. 유리의 투과량, 잎의 외곽 모양, 표면의 불투명도는 필요에 따라 별도 셰이더나 마스크로 지정합니다.

## 외부 PNG 사용

TextureCraft 등에서 만든 표면을 사용하려면 색상·OpenGL 노멀·ORM을 같은 방향과 범위로 내보냅니다. `swatch`에 이미지 세 장의 경로를 지정합니다. 마모 맵도 있다면 `mask`를 추가하고 마모 신호를 B에 넣습니다.

```python
root = Path("surfaces") / "porcelain"
palette["insulator"] = {
    "color": "#ECE6D7",
    "swatch": {
        "basecolor": root / "color.png",
        "normal": root / "tangent.png",
        "orm": root / "packed.png",
        "mask": root / "control.png",
    },
}
rects = atlas.bake("Workshop", palette, Path("out"), size=2048, seed=37)
```

파일 이름을 `basecolor.png`, `normal.png`, `orm.png`, 선택적으로 `mask.png`로 맞춘 폴더라면 `"swatch": root`로 줄일 수 있습니다. `make.py`는 제작 파일이 있는 폴더를 기준으로 상대 경로를 해석합니다. `atlas.bake()`를 직접 부를 때는 실행 중인 프로세스의 작업 폴더가 기준입니다.

외부 타일에도 `color`를 지정합니다. 표면은 원본 색상과 재질을 사용합니다. `mask`를 생략하면 `wear` 값을 B에 균일하게 채웁니다. `Mask`의 나머지 채널은 항상 ORM에서 다시 계산합니다. 각 입력은 타일의 사용 영역에 맞춰 늘이거나 줄이며, 해상도가 달라진 노멀은 필터링 후 길이를 1로 맞춥니다. 정확한 픽셀 대응이 필요하면 반환된 `w × h`에 맞춰 원본을 준비합니다.

외부 표면에 요철이 필요하면 같은 항목에 `span`과 `details`를 추가합니다. 입력 노멀에 요철 기울기를 더하고 방향을 다시 정규화합니다. `relief=0`이면 추가 요철만 꺼지고 원래 노멀은 유지됩니다. 마모 채널은 그대로 보존됩니다.
