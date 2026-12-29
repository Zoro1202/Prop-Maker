# Prop-Maker · Creación de recursos 3D con agentes de IA

[English](README.md) · [한국어](README.ko.md) · [日本語](README.ja.md) · [简体中文](README.zh-CN.md) · [Español](README.es.md)

[![Demostración de 20 segundos con renders y mallas originales del motor bóxer, el carrete y el carro](docs/demo.gif)](https://zoro1202.github.io/Prop-Maker/?lang=es)

**[Abrir la galería 3D](https://zoro1202.github.io/Prop-Maker/?lang=es)** · **[Descargar el ZIP de la habilidad](https://github.com/Zoro1202/Prop-Maker/releases/latest/download/prop-maker.zip)** · [Código fuente completo](https://github.com/Zoro1202/Prop-Maker/archive/refs/heads/main.zip) · [Instrucciones de la habilidad](prop-maker/SKILL.md)

Prop-Maker es una [habilidad para agentes](https://agentskills.io/specification) que permite crear objetos editables para videojuegos en Blender. Funciona con Claude Code, Codex y otros agentes compatibles. También puedes ejecutar las recetas de Python desde una terminal.

## Ejemplos de instrucciones y resultados

**La calidad depende del modelo de IA.** Los modelos más pequeños o con dificultades para seguir instrucciones complejas pueden alterar las proporciones, interrumpir los bucles de aristas o separar las piezas equivocadas. Las imágenes muestran el resultado de revisar y ajustar las recetas. Una sola petición puede producir un resultado distinto. En objetos complejos, revisa las formas básicas y la vista alámbrica antes de añadir detalles.

| Instrucción de ejemplo | Render de Blender |
|---|---|
| Crea un motor bóxer estático de seis cilindros refrigerado por aire. Une el ventilador, la correa y las poleas al cuerpo. Añade ocho aletas de refrigeración a cada cilindro y agrupa los tres tubos de escape de cada lado en un colector. | ![Motor bóxer de seis cilindros refrigerado por aire con seis trompetas de admisión, un ventilador con correa y dos colectores de escape](docs/BoxerSix.jpg) |
| Crea un carro de imprenta con una sola malla continua para el cuerpo y cuatro ruedas. Asigna un pivote a cada rueda, iguala la longitud de los dos mangos y comprueba que las cuatro ruedas toquen el suelo. | ![Carro con cuatro ruedas que giran por separado](docs/TypeCart.png) |

[**BoxerSix**](prop-maker/assets/boxer_six.py) · Una malla continua · 23 260 vértices de origen · 46 668 triángulos · Un atlas PBR 4K

## Instalación

Busca tu agente en la tabla. Descomprime el **ZIP de la habilidad** en la carpeta indicada para que dentro quede `prop-maker/SKILL.md`. Si has descargado el código fuente completo, ejecuta el comando desde la raíz del repositorio con Python 3.10 o una versión posterior.

| Agente | Carpeta de habilidades personales | Instalación desde el código fuente |
|---|---|---|
| [Claude Code](https://code.claude.com/docs/en/skills) | `~/.claude/skills/` | `python install.py claude` |
| [Codex](https://learn.chatgpt.com/docs/build-skills), [Gemini CLI](https://geminicli.com/docs/cli/skills/), [Copilot CLI](https://docs.github.com/en/copilot/how-tos/copilot-cli/customize-copilot/add-skills), [OpenCode](https://opencode.ai/docs/skills/) | `~/.agents/skills/` | `python install.py shared` |
| [GitHub Copilot en VS Code](https://code.visualstudio.com/docs/agents/reference/agent-skills-reference) | `~/.copilot/skills/` | `python install.py copilot` |
| [Cursor](https://cursor.com/docs/context/skills) | `~/.cursor/skills/` | `python install.py cursor` |

Puedes combinar varios destinos con `python install.py claude shared`. Para instalar la habilidad en un solo proyecto, añade `--project .` al comando y ejecútalo desde la raíz del proyecto con la ruta completa de `install.py`. Las carpetas de proyecto son `.claude/skills/`, `.agents/skills/`, `.github/skills/` y `.cursor/skills/`, respectivamente. El instalador conserva las copias existentes que difieran de la nueva. Si tu agente ya detecta `prop-maker` en otra ubicación, actualiza esa copia para evitar duplicados.

**Claude en la web y Cowork.** Sube el [ZIP de la habilidad](https://github.com/Zoro1202/Prop-Maker/releases/latest/download/prop-maker.zip) desde la [configuración de habilidades de Claude](https://claude.ai/customize/skills/yours). El [formato de carga](https://support.claude.com/en/articles/12512198-how-to-create-custom-skills) exige una única carpeta de habilidad en la raíz del ZIP. Para realizar una exportación completa desde una sesión remota, el entorno de esa sesión debe tener acceso a Blender.

## Cómo pedirle un modelo a tu agente

Inicia una sesión nueva. Usa `/prop-maker` en Claude Code, `$prop-maker` en Codex o menciona Prop-Maker en tu solicitud. En Gemini CLI, `/skills list` muestra las habilidades disponibles. Si tu agente solo tiene acceso a archivos, indícale la ruta de [SKILL.md](prop-maker/SKILL.md) y conserva junto a él las carpetas que lo acompañan.

```text
Usa Prop-Maker para crear un carro para tipos móviles y un armario para tintas de imprenta.
El carro debe tener un solo cuerpo y cuatro ruedas que giren de forma independiente.
Haz que las dos asas midan lo mismo y que todas las ruedas toquen el suelo a la misma altura.
Usa un atlas de texturas 4K compartido y muestra ambos objetos en una escena de ejemplo.
```

Indica las dimensiones, la superficie de montaje, las piezas móviles y la distancia habitual de la cámara. El agente responde en tu idioma. El catálogo de ejemplo está en inglés de forma predeterminada. Añade `--lang ko` al comando de exportación de Blender para generarlo en coreano.

## Ejecución del ejemplo

![Taller de imprenta con un carro para tipos móviles, un armario para tintas, un enrollacables y dos lámparas de trabajo](docs/PrintCorner.png)

Ejecuta los comandos desde la raíz del repositorio. Si has descomprimido la habilidad, sitúate en la carpeta que contiene `prop-maker/`. Elige una carpeta de salida nueva para cada ejecución.

| Entorno | Resultado |
|---|---|
| Python 3.10+ | Comprueba las dimensiones y la conectividad de la malla o exporta geometría OBJ editable con colores básicos en un archivo MTL. El borrador conserva las caras originales y la posición de las piezas en el conjunto. |
| Blender 4.5 LTS / 5.2 LTS / 5.3 | Despliega las UV, comprueba las intersecciones, hornea los mapas PBR y exporta el conjunto completo. Blender incluye Python y NumPy. |
| Unity 6 con URP | Permite crear prefabs vinculados a los archivos FBX y los materiales exportados. |

```sh
python prop-maker/scripts/make.py --validate-only
python prop-maker/scripts/make.py --draft-obj --out ./shape-draft
```

Guarda cada OBJ junto a su MTL. Los borradores omiten las UV, las texturas horneadas, los metadatos de los pivotes y la distribución de los objetos en la escena. Para obtener el paquete completo, usa la misma receta en Blender.

```sh
blender --background --factory-startup -t 4 --python-exit-code 1 --python prop-maker/scripts/make.py -- --out ./example-output --size 4096
```

Si Blender no está en `PATH`, usa la ruta completa del ejecutable. En PowerShell, escribe `&` antes de la ruta entre comillas. Abre `example-output/index.html` para revisar los resultados.

| Salida | Contenido |
|---|---|
| `Blender/` | Conjunto de modelos editables y escena de ejemplo |
| `Models/` | Archivos FBX individuales con pivotes independientes para las piezas móviles |
| `GLB/` | Conjunto de modelos y escena con texturas PBR integradas |
| `Textures/` | BaseColor, Normal, ORM y Mask |
| `UV/` | Diagramas del canal UV0 de los atlas compartidos, con un color por malla |
| `Previews/` | Renders de cada modelo y de las escenas |
| `Manifest.json` | Dimensiones, pivotes, número de superficies cerradas, recuentos de vértices del original y del GLB, costuras, islas UV y posiciones |

Cada rueda tiene su propio pivote. Las cuatro comparten una única malla con un perfil continuo que va desde el buje hasta el neumático, pasando por la llanta.

## Motor bóxer de seis cilindros refrigerado por aire

Cada bancada tiene tres cilindros. Las aristas parten de la brida del cárter, recorren las ocho aletas de refrigeración de cada cilindro y llegan hasta la culata. Los cables de encendido pasan por una guía en la rampa de combustible. Bajo cada bancada, tres tubos de escape se unen en un colector.

| Aristas originales | Lado del volante de inercia |
|---|---|
| ![Aristas del ventilador, la correa y los cilindros](docs/BoxerWire.jpg) | ![Vista trasera de los conductos de combustible y la brida del volante de inercia](docs/BoxerRear.jpg) |

<details>
<summary>Detalle del cilindro y vista alámbrica desde el mismo ángulo</summary>

| Con materiales | Flujo de aristas |
|---|---|
| ![Conducto de aceite delante de las aletas y la tapa de distribución](docs/BoxerDetail.jpg) | ![Aristas del conducto y del cilindro desde el mismo ángulo](docs/BoxerLoops.jpg) |

</details>

El modelo exterior es estático. El ventilador y las poleas están fijos al cuerpo. En la galería sin conexión, elige **Loop transition → BoxerSix** para ver las costuras UV. Los comandos generan el modelo y una vista previa con iluminación neutra. Las imágenes de esta página usan iluminación de estudio.

```sh
python prop-maker/scripts/make.py --recipe prop-maker/assets/boxer_six.py --validate-only
blender --background --factory-startup -t 4 --python-exit-code 1 --python prop-maker/scripts/make.py -- --recipe prop-maker/assets/boxer_six.py --out ./boxer-six --size 4096
blender --background --disable-autoexec ./boxer-six/Blender/boxer-six.blend --python-exit-code 1 --python prop-maker/scripts/check_blend.py -- --collection BoxerSix --body BoxerSix
```

## Silueta y flujo de aristas del enrollacables

![Enrollacables sin texturas en vistas frontal, oblicua y lateral](docs/ReelShape.png)

Las tres vistas muestran el [enrollacables](prop-maker/assets/printshop_reel.py) a la misma escala. La vista frontal permite ver por dónde sale el cable. De lado se distinguen los tres tramos que pasan por encima del tambor y los huecos entre ellos. El cable está modelado en 3D. Los tornillos avellanados y los anillos de poco relieve se representan con un mapa de normales.

| Salida anterior del cable | Bobinado continuo | Material 4K terminado |
|---|---|---|
| ![Cable que sobresale de la pared del tambor](docs/ReelBefore.png) | ![Bucles de cuadriláteros a lo largo del cable con las costuras UV en rojo](docs/ReelAfter.png) | ![Enrollacables de pared terminado](docs/CordReel.png) |
| 662 triángulos · 333 vértices originales | 1332 triángulos · 668 vértices originales | 1 superficie cerrada · 14 islas UV |

El cable se enrolla desde la parte posterior del eje hacia la delantera. El tramo que cuelga sigue la tangente de la última vuelta y comparte con ella una sección transversal de ocho vértices. Las divisiones angulares del tambor y del cable coinciden. Las aristas adicionales terminan en la superficie plana de la placa de montaje, de modo que cada contorno biselado conserva solo ocho esquinas.

El catálogo compara el número de vértices de cada pieza en el original y en el GLB. Las divisiones en las costuras UV y en los cambios de normal hacen que los 668 vértices originales del enrollacables se conviertan en 973 al exportar. Cada rueda ocupa una fila en la tabla de piezas y las cuatro comparten una sola malla en el GLB.

## Piezas móviles y flujo de aristas

Si hay piezas que podrían moverse y el encargo no especifica su función, el agente pregunta antes de modelar. Indica si necesitas un objeto estático, pivotes independientes o una animación. El exportador conserva los pivotes y guarda los datos de cada articulación en el manifiesto. La animación se prepara por separado.

| Motor bóxer de seis cilindros estático | Sección de un cilindro |
|---|---|
| ![Motor bóxer de seis cilindros estático](docs/FlatSix.png) | ![Sección de un cilindro](docs/FinSection.png) |
| La polea, las 36 aletas de refrigeración y el bloque forman una sola superficie cerrada. | La línea naranja sigue el perfil de corte de seis aletas. La turquesa marca la unión con el cárter. |

La [receta del motor](prop-maker/assets/flat_six.py) pasa de cuatro a ocho aristas en la parte plana de la brida. La sección de ocho vértices recorre cada aleta desde la base hasta el borde y vuelve a la base de la siguiente. El cojinete y la polea comparten 16 vértices. El modelo tiene 2600 vértices de origen y 5196 triángulos.

```sh
python prop-maker/scripts/make.py --recipe prop-maker/assets/flat_six.py --validate-only
blender --background --factory-startup -t 4 --python-exit-code 1 --python prop-maker/scripts/make.py -- --recipe prop-maker/assets/flat_six.py --out ./flat-six --size 4096
```

Para revisar un archivo creado directamente en Blender, ejecuta el [verificador de mallas](prop-maker/scripts/check_blend.py) sobre un solo objeto de juego. Indica tras `--moving` únicamente las piezas que deban moverse de forma independiente. La revisión se aplica a la pose actual.

```sh
blender --background --disable-autoexec ./flat-six/Blender/flat-six.blend --python-exit-code 1 --python prop-maker/scripts/check_blend.py -- --collection FlatSix --body FlatSix
```

## Patrones de malla reutilizables

En la [biblioteca de patrones](prop-maker/references/patterns.md) puedes adaptar las dimensiones de seis estructuras a tu referencia. Incluye arcos, cubiertas escalonadas, perfiles rectangulares, cables enrollados, aletas de refrigeración y transiciones entre bucles con distinto número de vértices. Una ventana retranqueada y un tirador saliente usan el mismo perfil rectangular.

| [ArchedOpening](prop-maker/assets/portal.py) | [panel_profile](prop-maker/assets/sash.py) | [roof_courses](prop-maker/assets/canopy.py) |
| --- | --- | --- |
| ![Arco con puerta abatible](docs/PortalOpen.png) | ![Ventana fija retranqueada](docs/Sash.png) | ![Seis hileras de pizarra](docs/Canopy.png) |
| 284 vértices · 564 triángulos | 92 vértices · 180 triángulos | 38 vértices · 72 triángulos |

Compara el modelo sin texturas y la referencia desde el mismo ángulo antes de repetir los detalles. El ejemplo comprueba el paso en nueve puntos y gira la puerta hacia fuera en incrementos de un grado para detectar contactos con el muro. Ajusta el eje local, la profundidad, el eje de giro y el ángulo según tu modelo.

Abre `patterns.html` en tu equipo para girar las mallas, alternar entre colores, aristas y costuras UV y comparar distintas medidas. Cada variante incluye su código Python. Añade `--lang ko` para abrir la galería en coreano.

```sh
python prop-maker/scripts/patterns.py --list
python prop-maker/scripts/patterns.py --show panel_profile
python prop-maker/scripts/patterns.py --gallery ./patterns.html
python prop-maker/scripts/make.py --recipe prop-maker/assets/canopy.py --validate-only
blender --background --factory-startup -t 4 --python-exit-code 1 --python prop-maker/scripts/make.py -- --recipe prop-maker/assets/portal.py --out ./portal --size 2048
blender --background --disable-autoexec ./portal/Blender/portal.blend --python-exit-code 1 --python prop-maker/scripts/check_blend.py -- --body Portal_Body --moving Portal_Leaf --opening Portal_Leaf Y .5 --swing Portal_Leaf Z -90
```

## Coordenadas UV de los objetos estáticos

Ambos modos UV exigen una sola superficie cerrada por pieza rígida. De forma predeterminada, Blender despliega las UV por las costuras, comprueba si hay islas invertidas o superpuestas y transfiere los colores y las normales a UV0. Usa `unwrap=False` para repetir los mosaicos anteriores. Los archivos de Blender incorporan las texturas BaseColor, Normal y ORM.

![Islas UV del atlas compartido del taller de imprenta](docs/Workshop.svg)

Los cinco objetos comparten un atlas 4K. La rueda solo aparece una vez. Abre el diagrama UV desde el catálogo para comprobar el número de costuras y la separación entre las islas.

```text
Usa Prop-Maker para modelar un enrollacables de pared como una sola superficie cerrada.
Prolonga los bucles de aristas del cable hasta el extremo libre y hornea las ranuras poco profundas y los tornillos en el mapa de normales.
Muestra vistas sin texturas de frente, en ángulo y de lado. Compara después las mallas en modo alámbrico y los recuentos de vértices desde el mismo ángulo.
```

## Cómo crear otro objeto

Guarda el ejemplo del expositor de la [guía de modelado](prop-maker/references/authoring.md) como `my_props.py`. Define la paleta, la malla, las piezas y sus posiciones en `build()`. La [receta del taller de imprenta](prop-maker/assets/printshop.py) muestra formas más complejas. Revisa las recetas antes de usarlas porque `--recipe` ejecuta código Python.

```sh
python prop-maker/scripts/make.py --recipe ./my_props.py --validate-only
blender --background --factory-startup -t 4 --python-exit-code 1 --python prop-maker/scripts/make.py -- --recipe ./my_props.py --out ./my-output --size 2048
```

Los tamaños de atlas admitidos son 1024, 2048 y 4096. Añade `--skip-render` para omitir los renders de vista previa. Consulta la [guía de materiales](prop-maker/references/materials.md) para trabajar con mapas PBR externos, desgaste y relieve.

Para usar [Unity URP](prop-maker/references/unity.md), copia el [importador](prop-maker/assets/Editor/PropMakerImporter.cs) en `Assets/Editor`. Elige **Tools → Prop Maker → Import Folder...** y selecciona la carpeta que contiene `Manifest.json`. Los prefabs de la escena aparecen en `Assets/PropMaker/<slug>/Layouts`. Configura el comportamiento de los objetos, los colliders y la ubicación de cada elemento en tu propia escena.

## Licencia

[Licencia MIT](LICENSE) · Copyright (c) 2026 Zoro1202
