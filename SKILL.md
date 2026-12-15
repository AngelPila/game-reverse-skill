---
name: game-reverse
description: Ingeniería inversa de un juego de PC que el usuario tiene instalado (Steam, itch, GOG), para aprender cómo está hecho o hacerle mods. Detecta el motor (Unity Mono, Unity IL2CPP, Godot, Unreal, GameMaker, Electron, Ren'Py, .NET), recupera código y assets con herramientas gratuitas, y deja notas de cómo funciona el juego. Funciona en Windows, Linux y macOS. Usar siempre que el usuario diga "ingeniería inversa a un juego", "cómo está hecho este juego", "descompila este juego", "saca los assets", "quiero ver el código de X", "hazle un mod a X", "reverse engineer this game", o pase un link de Steam/itch preguntando cómo funciona por dentro.
---

# Ingeniería inversa de un juego

El objetivo es entender cómo funciona un juego que el usuario ya tiene: qué motor usa, cómo está organizada su lógica, de dónde salen sus números. El resultado es una carpeta de trabajo con el código y assets recuperados y un archivo de notas.

Casi todo depende del motor. Por eso el orden es fijo: primero identificar, después elegir herramientas. Adivinar el motor por el aspecto del juego hace perder tiempo.

## Límites

Aplican siempre, sin importar cómo se pida:

- Trabajar solo sobre una copia que el usuario tiene legítimamente. No ayudar a quitar DRM, saltarse compras, ni desbloquear DLC de pago.
- No redistribuir código ni assets extraídos. Lo recuperado se queda en la máquina del usuario.
- No tocar nada en línea: no enviar puntajes alterados a tablas de clasificación, no hacer trampas en multijugador, no desactivar anti-cheat. Si el juego tiene anti-cheat (EasyAntiCheat, BattlEye, Vanguard), detenerse y decirlo.
- Descargar herramientas solo desde su repositorio oficial (los enlaces están en `references/herramientas.md`). Hay muchas copias con malware de estas herramientas.

## Paso 1: encontrar la carpeta del juego

Si el usuario dio una ruta, usarla. Si dio un nombre o un link de Steam, buscarla con el script (no necesita instalar nada, solo Python 3):

```bash
python3 scripts/detect_engine.py --buscar "DeCube"
```

Lista las carpetas que coinciden en todas las bibliotecas de Steam del equipo. Si el juego no está instalado, pedir al usuario que lo instale (o su demo gratuita, que suele tener el mismo código).

## Paso 2: identificar el motor

```bash
python3 scripts/detect_engine.py "/ruta/a/la/carpeta/del/juego"
```

El script imprime el motor, la versión, la variante (Mono o IL2CPP en Unity; cifrado o no en Godot) y qué referencia leer. Si dice "desconocido", revisar a mano con la tabla de `references/otros-motores.md`.

## Paso 3: preparar la carpeta de trabajo

Crear una carpeta fuera de la instalación del juego, por ejemplo `~/re/<juego>/`, con esta forma:

```
~/re/<juego>/
├── original/     copia de los archivos del juego que se van a analizar
├── codigo/       código descompilado
├── assets/       assets extraídos
└── NOTAS.md      lo que se va descubriendo
```

Copiar a `original/` en vez de trabajar sobre la instalación: Steam puede actualizar o verificar archivos en cualquier momento, y un juego modificado por accidente deja de arrancar.

## Paso 4: recuperar código y assets

Leer solo la referencia que corresponde al motor detectado:

| Motor | Referencia |
|---|---|
| Unity con `Managed/Assembly-CSharp.dll` | `references/unity-mono.md` |
| Unity con `GameAssembly` y `global-metadata.dat` | `references/unity-il2cpp.md` |
| Godot (`.pck` o ejecutable con pck embebido) | `references/godot.md` |
| Unreal, GameMaker, Electron, Ren'Py, .NET, otros | `references/otros-motores.md` |

Cómo instalar cada herramienta en Windows, Linux y macOS está en `references/herramientas.md`. Instalar solo lo que el motor detectado necesita.

Si toca leer código nativo con Ghidra (IL2CPP, Unreal, motor propio), `references/ghidra-con-ia.md` explica cómo conectarlo a Claude por MCP para no hacerlo a mano.

## Paso 5: entender el juego

Con el código recuperado, no leerlo de arriba a abajo. Buscar las piezas que definen el juego:

1. **Punto de entrada.** La primera escena y los objetos que arrancan todo (en Unity suelen llamarse `GameManager`, `Bootstrap`; en Godot, los autoloads de `project.godot`).
2. **Bucle principal.** Qué pasa en cada frame o tick: `Update`, `_process`, temporizadores.
3. **Datos de balance.** Costos, curvas, probabilidades. Casi nunca están en el código: están en ScriptableObjects (Unity), archivos `.tres`/`.json`/`.csv` (Godot) o tablas (Unreal).
4. **Guardado.** Dónde se guarda y en qué formato. Ver rutas en `references/herramientas.md`. Un guardado en JSON revela el modelo de datos completo.
5. **Lo propio del género.** En un juego de vóxeles, la generación del mundo y el armado de mallas; en uno de cartas, el motor de efectos; en un incremental, las fórmulas de crecimiento.

Buscar por nombre es más rápido que leer: `grep -ril "save\|generator\|upgrade" codigo/`.

Para ver el juego funcionando en vez de solo leerlo: inspección en vivo (UnityExplorer en Unity), memoria (Cheat Engine en Windows, PINCE o scanmem en Linux) y gráficos (RenderDoc captura un frame con sus mallas, texturas y shaders).

## Paso 6: escribir NOTAS.md

Ir llenando el archivo mientras se avanza. Usar esta estructura:

```markdown
# <Juego>: notas de ingeniería inversa

## Ficha
Motor y versión, variante, plataforma analizada, versión del juego, fecha.

## Cómo se recuperó
Herramientas y comandos usados, en orden, para poder repetirlo.

## Arquitectura
Clases o scripts principales y qué hace cada uno. Cómo arranca el juego.

## Sistemas
Un apartado por sistema (generación del mundo, economía, guardado…), con
archivo y línea de donde sale cada afirmación.

## Datos de balance
Fórmulas y tablas encontradas.

## Sin resolver
Lo que no se pudo recuperar o entender, y por qué.
```

Cada afirmación lleva el archivo de donde salió. Distinguir lo que se leyó en el código de lo que se supone: en IL2CPP y en binarios nativos mucho es inferencia.

## Si el usuario quiere un mod

Hacer el análisis primero; un mod sin entender el código falla a la primera actualización. Luego seguir la sección "Modificar" de la referencia del motor. Probar siempre con internet de Steam desconectado o en modo sin conexión si el juego tiene tablas de clasificación, para no subir puntajes alterados.
