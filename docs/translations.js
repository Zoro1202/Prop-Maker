export const strings = {
  en: {
    gallery: "3D gallery",
    repo: "GitHub",
    download: "Download skill",
    language: "Language",
    render: "Render",
    solid: "3D model",
    wire: "Wireframe",
    seams: "UV seams",
    viewer: "Model viewer",
    rotate: "Auto-rotate",
    pause: "Pause rotation",
    reset: "Reset view",
    expand: "Full screen",
    close: "Exit full screen",
    in: "Zoom in",
    out: "Zoom out",
    help: "Drag to orbit · Scroll to zoom",
    touch: "Drag to orbit · Pinch to zoom",
    keyboard: "Use arrow keys to orbit, Shift and arrow keys to pan, + and − to zoom, and 0 to reset.",
    loading: "Loading mesh…",
    error: "3D preview unavailable. View the render or try another browser.",
    retry: "Try again",
    prompt: "Example prompt",
    copy: "Copy",
    copied: "Copied",
    copyError: "Select the prompt to copy it manually.",
    vertices: "Vertices",
    triangles: "Triangles",
    size: "Dimensions",
    source: "View recipe",
    collection: "Models",
    previous: "Previous model",
    next: "Next model",
    note: "These renders come from reviewed and refined recipes. Smaller or less capable AI models may distort proportions, break edge loops or misidentify moving parts.",
    helpLink: "Installation",
    license: "MIT license",
    photo: "Open full render",
    meshNote: "3D views use base colors without baked textures.",
    static: "Static",
    moving: "Moving parts",
    models: {
      BoxerSix: {
        name: "Air-cooled boxer six",
        short: "Boxer six",
        prompt: "Build a static air-cooled flat-six. Connect the fan, belt and pulleys to the body. Give each cylinder eight cooling fins and merge the three exhaust pipes on each side into a collector."
      },
      CordReel: {
        name: "Wall-mounted reel",
        short: "Cable reel",
        prompt: "Build a static wall-mounted cable reel as one closed mesh. Wind the cable from back to front and let the free end follow the tangent of the last turn. Bake shallow grooves and screws into the normal map."
      },
      TypeCart: {
        name: "Print shop cart",
        short: "Type cart",
        prompt: "Build a print shop cart with one connected body and four wheels. Give each wheel its own pivot, match the handle lengths and keep all four tires on the ground."
      },
      Portal: {
        name: "Arched doorway",
        short: "Arched door",
        prompt: "Cut a 1.16 m wide arch through a 28 cm thick wall. Keep the stone trim fixed. Give the wooden door a hinge pivot and check that it swings outward 90° without touching the frame."
      },
      Sash: {
        name: "Recessed window",
        short: "Window",
        prompt: "Build a fixed window panel 1.52 m wide and 1.72 m tall. Recess two opaque panes into a painted frame with a central mullion. Connect the frame and stone surround to the wall in one mesh."
      },
      Canopy: {
        name: "Slate canopy",
        short: "Canopy",
        prompt: "Build a 2.4 m wide slate canopy with six overlapping rows. Model the stepped edges and underside as one closed mesh. Bake the staggered joints between tiles into the normal map."
      },
      FlatSix: {
        name: "Compact flat-six",
        short: "Flat-six",
        prompt: "Build a compact, static flat-six with six cooling fins per cylinder. Keep the pulley and housing in one closed mesh. Carry the same eight edge paths through every fin and into each cylinder head."
      }
    }
  },
  ko: {
    gallery: "3D 갤러리",
    repo: "GitHub",
    download: "스킬 다운로드",
    language: "언어",
    render: "렌더 이미지",
    solid: "3D 모델",
    wire: "와이어프레임",
    seams: "UV 심",
    viewer: "모델 뷰어",
    rotate: "자동 회전",
    pause: "회전 일시 정지",
    reset: "시점 초기화",
    expand: "전체 화면",
    close: "전체 화면 종료",
    in: "확대",
    out: "축소",
    help: "드래그로 회전 · 휠로 확대 및 축소",
    touch: "드래그로 회전 · 두 손가락으로 확대 및 축소",
    keyboard: "방향키로 회전하고 Shift와 방향키로 화면을 이동합니다. +와 −로 확대하거나 축소하고 0으로 시점을 초기화합니다.",
    loading: "메시를 불러오는 중…",
    error: "3D 미리보기를 열 수 없습니다. 렌더 이미지를 보거나 다른 브라우저에서 시도해 주세요.",
    retry: "다시 시도",
    prompt: "예시 프롬프트",
    copy: "복사",
    copied: "복사됨",
    copyError: "프롬프트를 선택해 직접 복사해 주세요.",
    vertices: "정점",
    triangles: "삼각형",
    size: "치수",
    source: "제작 코드 보기",
    collection: "모델 목록",
    previous: "이전 모델",
    next: "다음 모델",
    note: "이 이미지는 제작 코드를 검토하고 다듬은 뒤 렌더링한 결과입니다. 소형 AI 모델이나 복잡한 지시에 약한 모델은 비율을 잘못 잡거나 엣지 흐름과 가동부 분리를 놓칠 수 있습니다.",
    helpLink: "설치 방법",
    license: "MIT 라이선스",
    photo: "렌더 이미지 원본 열기",
    meshNote: "3D 보기에서는 베이크한 텍스처를 제외하고 기본 색상만 표시합니다.",
    static: "고정형",
    moving: "가동부",
    models: {
      BoxerSix: {
        name: "공랭식 6기통 박서 엔진",
        short: "공랭식 박서 엔진",
        prompt: "공랭식 수평대향 6기통 엔진을 정적 소품으로 만들어 주세요. 냉각팬과 벨트, 풀리를 몸체에 연결하고 실린더마다 방열 핀을 8개씩 넣어 주세요. 양쪽 배기관은 3개씩 하나의 집합관으로 모아 주세요."
      },
      CordReel: {
        name: "벽걸이 전선 릴",
        short: "전선 릴",
        prompt: "고정형 벽걸이 전선 릴을 하나의 닫힌 메시로 만들어 주세요. 전선은 뒤에서 앞으로 감고, 끝부분은 마지막 감김의 접선 방향으로 늘어뜨려 주세요. 얕은 홈과 나사는 노멀 맵에 베이크해 주세요."
      },
      TypeCart: {
        name: "인쇄소용 활자 운반 수레",
        short: "활자 운반 수레",
        prompt: "인쇄소용 수레를 몸체 하나와 바퀴 네 개로 만들어 주세요. 바퀴마다 회전축을 따로 두고, 양쪽 손잡이 길이를 맞춰 주세요. 바퀴 네 개가 모두 바닥에 닿아야 합니다."
      },
      Portal: {
        name: "아치형 통로와 여닫이문",
        short: "아치형 문",
        prompt: "두께 28cm인 벽에 폭 1.16m의 아치형 통로를 뚫어 주세요. 석재 테두리는 벽에 고정하고 나무 문짝에만 경첩 회전축을 두세요. 문을 바깥쪽으로 90° 열 때 문틀에 닿지 않는지 확인해 주세요."
      },
      Sash: {
        name: "안으로 들어간 고정창",
        short: "고정창",
        prompt: "폭 1.52m, 높이 1.72m의 고정창 패널을 만들어 주세요. 도색한 창틀 가운데에 세로대를 두고 불투명 유리 두 장을 안쪽으로 들여 넣으세요. 창틀과 석재 테두리는 벽과 하나의 메시로 연결해 주세요."
      },
      Canopy: {
        name: "슬레이트 차양",
        short: "차양",
        prompt: "폭 2.4m의 차양에 슬레이트를 여섯 단으로 겹쳐 얹어 주세요. 각 단의 턱과 차양 밑면은 하나의 닫힌 메시로 만들고, 줄마다 엇갈리는 슬레이트 이음새는 노멀 맵에 베이크해 주세요."
      },
      FlatSix: {
        name: "소형 수평대향 6기통 엔진",
        short: "소형 6기통 엔진",
        prompt: "실린더마다 방열 핀 6개가 달린 소형 수평대향 6기통 엔진을 고정형으로 만들어 주세요. 풀리와 몸체는 하나의 닫힌 메시로 연결하세요. 엣지 8줄이 각 실린더의 방열 핀을 지나 헤드까지 끊기지 않게 해 주세요."
      }
    }
  },
  ja: {
    gallery: "3D ギャラリー",
    repo: "GitHub",
    download: "スキルをダウンロード",
    language: "言語",
    render: "レンダー画像",
    solid: "3D モデル",
    wire: "ワイヤーフレーム",
    seams: "UV シーム",
    viewer: "モデルビューア",
    rotate: "自動回転",
    pause: "回転を一時停止",
    reset: "視点をリセット",
    expand: "全画面表示",
    close: "全画面表示を終了",
    in: "拡大",
    out: "縮小",
    help: "ドラッグで回転 · スクロールで拡大・縮小",
    touch: "ドラッグで回転 · ピンチで拡大・縮小",
    keyboard: "矢印キーで回転、Shift と矢印キーで平行移動、+ と − で拡大・縮小、0 で視点をリセットできます。",
    loading: "メッシュを読み込み中…",
    error: "3D プレビューを表示できません。レンダー画像を見るか、別のブラウザでお試しください。",
    retry: "再試行",
    prompt: "プロンプト例",
    copy: "コピー",
    copied: "コピーしました",
    copyError: "プロンプトを選択して手動でコピーしてください。",
    vertices: "頂点数",
    triangles: "三角形数",
    size: "寸法",
    source: "制作コードを見る",
    collection: "モデル一覧",
    previous: "前のモデル",
    next: "次のモデル",
    note: "画像は制作コードを確認し、調整してからレンダリングしたものです。小型の AI モデルや複雑な指示が苦手なモデルでは、比率やエッジの流れが崩れたり、可動部を正しく分けられなかったりすることがあります。",
    helpLink: "インストール方法",
    license: "MIT ライセンス",
    photo: "レンダー画像を原寸で開く",
    meshNote: "3D 表示にはベイク済みのテクスチャを使わず、ベースカラーのみを適用しています。",
    static: "固定式",
    moving: "可動部",
    models: {
      BoxerSix: {
        name: "空冷水平対向 6 気筒エンジン",
        short: "空冷ボクサー 6 気筒",
        prompt: "空冷水平対向 6 気筒エンジンを静的なプロップとして作ってください。冷却ファン、ベルト、プーリーを本体につなぎ、各シリンダーに冷却フィンを 8 枚ずつ設けてください。左右それぞれ 3 本の排気管を 1 本の集合管にまとめてください。"
      },
      CordReel: {
        name: "壁掛け式ケーブルリール",
        short: "ケーブルリール",
        prompt: "固定式の壁掛けケーブルリールを、閉じた 1 つのメッシュで作ってください。ケーブルを奥から手前へ巻き、最後の 1 巻きの接線方向に先端を垂らしてください。浅い溝とねじはノーマルマップにベイクしてください。"
      },
      TypeCart: {
        name: "印刷所の活字運搬台車",
        short: "活字運搬台車",
        prompt: "印刷所で使う台車を、ひと続きの車体と 4 個の車輪で作ってください。車輪ごとに回転軸を設定し、左右のハンドルの長さをそろえ、すべての車輪が地面に接するようにしてください。"
      },
      Portal: {
        name: "アーチ形の通路と開き戸",
        short: "アーチ形の扉",
        prompt: "厚さ 28 cm の壁に幅 1.16 m のアーチ形の通路を貫通させてください。石の縁取りは壁に固定し、木の扉に蝶番の回転軸を設定してください。外側に 90° 開いても枠に触れないことを確認してください。"
      },
      Sash: {
        name: "奥まった固定窓",
        short: "固定窓",
        prompt: "幅 1.52 m、高さ 1.72 m の固定窓パネルを作ってください。塗装した窓枠の中央に縦桟を入れ、不透明なガラス 2 枚を奥にはめ込んでください。窓枠と石の縁取りは壁とひと続きのメッシュにしてください。"
      },
      Canopy: {
        name: "スレート葺きのひさし",
        short: "ひさし",
        prompt: "幅 2.4 m のひさしにスレートを 6 段重ねて葺いてください。各段の縁とひさしの裏面を、閉じた 1 つのメッシュにまとめてください。段ごとにずらした継ぎ目はノーマルマップにベイクしてください。"
      },
      FlatSix: {
        name: "小型の水平対向 6 気筒エンジン",
        short: "小型 6 気筒",
        prompt: "各シリンダーに冷却フィンを 6 枚備えた小型の水平対向 6 気筒エンジンを、可動部なしで作ってください。プーリーとケースを閉じた 1 つのメッシュにし、8 本のエッジの流れをフィンからヘッドまでつないでください。"
      }
    }
  },
  "zh-CN": {
    gallery: "3D 展厅",
    repo: "GitHub",
    download: "下载技能包",
    language: "语言",
    render: "渲染图",
    solid: "3D 模型",
    wire: "线框",
    seams: "UV 接缝",
    viewer: "模型查看器",
    rotate: "自动旋转",
    pause: "暂停旋转",
    reset: "重置视角",
    expand: "全屏显示",
    close: "退出全屏",
    in: "放大",
    out: "缩小",
    help: "拖动旋转 · 滚轮缩放",
    touch: "拖动旋转 · 双指缩放",
    keyboard: "按方向键旋转，按住 Shift 并按方向键平移，用 + 和 − 缩放，按 0 重置视角。",
    loading: "正在加载网格…",
    error: "无法显示 3D 预览。请查看渲染图或换用其他浏览器。",
    retry: "重试",
    prompt: "提示词示例",
    copy: "复制",
    copied: "已复制",
    copyError: "请选中提示词，手动复制。",
    vertices: "顶点数",
    triangles: "三角面数",
    size: "尺寸",
    source: "查看建模代码",
    collection: "模型列表",
    previous: "上一个模型",
    next: "下一个模型",
    note: "这些渲染图使用经过检查和调整的建模代码生成。小型 AI 模型或不擅长处理复杂指令的模型可能把握不准比例、破坏布线，或错误地拆分活动部件。",
    helpLink: "安装说明",
    license: "MIT 许可证",
    photo: "打开原尺寸渲染图",
    meshNote: "3D 视图仅显示基础色，未应用烘焙纹理。",
    static: "静态",
    moving: "活动部件",
    models: {
      BoxerSix: {
        name: "风冷水平对置六缸发动机",
        short: "风冷六缸发动机",
        prompt: "制作一台静态的风冷水平对置六缸发动机。将冷却风扇、皮带和皮带轮与机体连成一体。每个气缸配 8 片散热片，每侧的 3 根排气管汇入同一根集气管。"
      },
      CordReel: {
        name: "壁挂式电缆卷盘",
        short: "电缆卷盘",
        prompt: "用一个闭合网格制作静态的壁挂式电缆卷盘。将电缆从后向前缠绕，让垂下的线头沿最后一圈的切线方向引出。将浅槽和螺钉烘焙到法线贴图中。"
      },
      TypeCart: {
        name: "印刷车间手推车",
        short: "手推车",
        prompt: "制作一辆印刷车间用的手推车，车身为一个连通网格，另有 4 个车轮。为每个车轮单独设置旋转轴心，确保两侧把手等长、4 个车轮都能接触地面。"
      },
      Portal: {
        name: "拱形通道与平开门",
        short: "拱形门",
        prompt: "在厚 28 厘米的墙上开一个宽 1.16 米的拱形通道，确保开口贯穿墙体。把石质包边固定在墙上，为木门单独设置铰链转轴。检查门向外开启 90° 时是否会碰到门框。"
      },
      Sash: {
        name: "内凹式固定窗",
        short: "固定窗",
        prompt: "制作一块宽 1.52 米、高 1.72 米的固定窗墙板。在涂漆窗框中间加一根竖梃，把两块不透明的玻璃嵌入窗框深处。将窗框、石质包边和墙面连成一个网格。"
      },
      Canopy: {
        name: "石板瓦雨篷",
        short: "雨篷",
        prompt: "制作一个宽 2.4 米的雨篷，铺上六排相互搭接的石板瓦。将每排凸出的边缘和雨篷底面连成一个闭合网格，把各排错开的瓦缝烘焙到法线贴图中。"
      },
      FlatSix: {
        name: "紧凑型水平对置六缸发动机",
        short: "紧凑型六缸发动机",
        prompt: "制作一台静态的紧凑型水平对置六缸发动机，每个气缸配 6 片散热片。让皮带轮和机体组成一个闭合网格。每个气缸上保留 8 条连续的边线，穿过散热片一直延伸到气缸盖。"
      }
    }
  },
  es: {
    gallery: "Galería 3D",
    repo: "GitHub",
    download: "Descargar habilidad",
    language: "Idioma",
    render: "Render",
    solid: "Modelo 3D",
    wire: "Vista alámbrica",
    seams: "Costuras UV",
    viewer: "Visor de modelos",
    rotate: "Giro automático",
    pause: "Pausar giro",
    reset: "Restablecer vista",
    expand: "Pantalla completa",
    close: "Salir de pantalla completa",
    in: "Acercar",
    out: "Alejar",
    help: "Arrastra para girar · Usa la rueda para el zoom",
    touch: "Arrastra para girar · Pellizca para ajustar el zoom",
    keyboard: "Usa las flechas para girar, Mayús y las flechas para desplazar la vista, + y − para ajustar el zoom y 0 para restablecer la vista.",
    loading: "Cargando la malla…",
    error: "La vista 3D no está disponible. Abre el render o prueba con otro navegador.",
    retry: "Volver a intentar",
    prompt: "Instrucción de ejemplo",
    copy: "Copiar",
    copied: "Copiado",
    copyError: "Selecciona la instrucción para copiarla manualmente.",
    vertices: "Vértices",
    triangles: "Triángulos",
    size: "Dimensiones",
    source: "Ver receta",
    collection: "Modelos",
    previous: "Modelo anterior",
    next: "Modelo siguiente",
    note: "Estos renders se hicieron con recetas revisadas y ajustadas. Los modelos de IA más pequeños o con dificultades para seguir instrucciones complejas pueden alterar las proporciones, interrumpir el flujo de aristas o identificar mal las piezas móviles.",
    helpLink: "Instalación",
    license: "Licencia MIT",
    photo: "Abrir el render a tamaño completo",
    meshNote: "Las vistas 3D muestran los colores base sin las texturas horneadas.",
    static: "Estático",
    moving: "Piezas móviles",
    models: {
      BoxerSix: {
        name: "Bóxer de seis cilindros",
        short: "Bóxer de seis",
        prompt: "Crea un motor bóxer estático de seis cilindros refrigerado por aire. Une el ventilador, la correa y las poleas al cuerpo. Añade ocho aletas de refrigeración a cada cilindro y agrupa los tres tubos de escape de cada lado en un colector."
      },
      CordReel: {
        name: "Enrollacables de pared",
        short: "Enrollacables",
        prompt: "Modela un enrollacables de pared fijo como malla cerrada. Enrolla el cable de atrás hacia delante y deja el extremo tangente a la última vuelta. Hornea las ranuras poco profundas y los tornillos en el mapa de normales."
      },
      TypeCart: {
        name: "Carro de imprenta",
        short: "Carro",
        prompt: "Crea un carro de imprenta con una sola malla continua para el cuerpo y cuatro ruedas. Asigna un pivote a cada rueda, iguala la longitud de los dos mangos y comprueba que las cuatro ruedas toquen el suelo."
      },
      Portal: {
        name: "Puerta en arco",
        short: "Puerta",
        prompt: "Abre un arco de 1,16 m en un muro de 28 cm de grosor. Fija el cerco de piedra. Sitúa el pivote en la bisagra y comprueba que la puerta de madera abra 90° hacia fuera sin rozar el cerco."
      },
      Sash: {
        name: "Ventana retranqueada",
        short: "Ventana",
        prompt: "Modela un panel de ventana fija de 1,52 × 1,72 m. Empotra dos cristales opacos en un marco pintado con montante central. Une el marco, el cerco de piedra y el muro en una sola malla."
      },
      Canopy: {
        name: "Marquesina de pizarra",
        short: "Marquesina",
        prompt: "Crea una marquesina de 2,4 m de ancho con seis hileras de pizarra superpuestas. Modela los bordes escalonados y la cara inferior en una sola malla cerrada. Hornea las juntas alternadas en el mapa de normales."
      },
      FlatSix: {
        name: "Bóxer compacto",
        short: "Motor plano",
        prompt: "Crea un bóxer compacto y estático de seis cilindros con seis aletas por cilindro. Une la polea y la carcasa en una sola malla cerrada. Prolonga ocho líneas continuas de aristas por las aletas hasta cada culata."
      }
    }
  }
};
