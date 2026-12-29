# Unity URP로 가져오기

Unity 6의 URP 프로젝트에서 사용합니다. 임포터는 프로젝트에 설치된 `Universal Render Pipeline/Lit` 셰이더를 사용합니다. 패키지나 렌더 파이프라인 설정은 변경하지 않습니다.

## 가져오기

1. 스킬의 [PropMakerImporter.cs](../assets/Editor/PropMakerImporter.cs)를 대상 프로젝트의 `Assets/Editor/`에 복사합니다. 같은 이름의 파일이 있다면 기존 파일을 보존하고 중복된 임포터가 없는지 확인합니다.
2. Unity가 컴파일을 마치면 편집 모드에서 **Tools → Prop Maker → Import Folder...** 를 선택합니다.
3. `Manifest.json`, `Models/`, `Textures/`가 함께 있는 내보내기 폴더를 선택합니다. 결과 폴더가 Project 창에서 선택됩니다.
4. 개별 모델은 `Models/<id>.fbx`, 조합은 `Layouts/<id>.prefab`을 씬에 드래그합니다. 임포터는 미리보기 씬에서 조합을 만들고, 열려 있는 씬에 배치하거나 콜라이더를 추가하지 않습니다.

결과는 `Assets/PropMaker/<slug>/`에 저장됩니다. 같은 경로가 있으면 `<slug>-2`, `<slug>-3` 순서로 빈 경로를 찾습니다. 기존 씬과 프리팹은 이전 모델을 계속 참조합니다. 새 버전을 쓰려면 필요한 인스턴스만 교체합니다. 다른 프로젝트로 옮길 때는 결과 폴더와 `.meta` 파일을 함께 복사합니다.

## 데이터 규칙

- `Manifest.json`은 UTF-8, `format`은 `1`입니다. `slug`는 소문자로 시작하고 소문자·숫자·하이픈을 허용합니다. ID는 영문자로 시작하며 영문자·숫자·밑줄을 허용합니다. 같은 목록에서 대소문자만 다른 이름은 중복으로 처리합니다.
- 각 `Models/<id>.fbx`는 하나 이상의 강체 메시를 담습니다. 모든 렌더러의 원본 재질 이름은 `M_<family>`입니다. 임포터는 이 이름을 `Materials/M_<family>.mat`에 연결합니다. UV0, 법선, 접선과 모델의 미터 단위 크기를 확인합니다.
- 기준축은 위쪽 `+Y`, 전방 `-Z`입니다. 바닥형의 최저점은 Y=0, 천장형의 최고점은 Y=0, 벽형의 뒷면은 Z=0에 둡니다. 모델 크기나 설치면 위치가 기준에서 3 mm 이상 어긋나면 가져오기를 중단합니다.
- 배치의 `p`는 부모 기준 위치이며 단위는 미터입니다. `yaw`는 Y축 회전각을 도 단위로 표시하고, `scale`은 양의 균일 배율입니다. 같은 모델을 여러 번 배치하면 `<id>_001`, `<id>_002`처럼 구분하며 원본 FBX의 메시와 재질을 공유합니다.

## 텍스처와 재질

`Textures/`의 네 PNG는 아틀라스의 `size`와 같은 정사각형 8비트 이미지입니다. 색상·노멀·ORM은 RGB, 마스크는 RGBA입니다.

| 파일 | Unity 연결 | 색 공간과 데스크톱 압축 |
| --- | --- | --- |
| `<family>_BaseColor.png` | Base Map | sRGB, BC7 |
| `<family>_Normal.png` | Normal Map, OpenGL 접선 공간, 녹색 채널 유지 | 선형, BC5 |
| `<family>_Mask.png` | Metallic Map과 Occlusion Map이 한 장을 공유 | 선형, BC7 |
| `<family>_ORM.png` | 입력 형식만 확인하고 원본 폴더에 보존 | 다른 도구용 AO·거칠기·금속도 |

마스크의 R은 금속도, G는 주변광 차폐, B는 마모도, A는 매끄러움입니다. A에는 `1 − 거칠기`가 들어 있습니다. URP Lit은 R·G·A를 사용하고, B는 사용자 셰이더에서 활용할 수 있습니다.

## 자동화와 오류 확인

Editor 코드에서는 `PropMaker.Editor.PropMakerImporter.Import(folder)`에 내보내기 폴더의 절대 경로를 전달합니다. 성공하면 새 결과 폴더의 Unity 에셋 경로가 반환됩니다.

오류가 발생하면 Console에서 파일명과 원인을 확인합니다. 모델 오류는 먼저 FBX의 재질 이름, 단위, 원점, UV0을 확인합니다. 가져오기가 도중에 실패하면 메시지에 표시된 `Assets/PropMaker/import-…`에 중간 파일이 남을 수 있습니다. 이 폴더는 검사 후 필요 없을 때만 정리합니다.
