# Otros motores

## Identificación manual

Si `detect_engine.py` no reconoce el juego, mirar la carpeta:

| Qué hay | Motor |
|---|---|
| `Engine/`, `<Juego>/Content/Paks/*.pak`, exe `*-Shipping.exe` | Unreal |
| `data.win` (o `game.unx` en Linux) | GameMaker |
| `resources/app.asar` o `package.nw` | Electron / NW.js |
| `renpy/`, `game/*.rpa`, `game/*.rpyc` | Ren'Py |
| `*.love` o exe con zip pegado | LÖVE |
| `www/js/rpg_core.js`, `*.rgss3a` | RPG Maker |
| `MonoGame.Framework.dll`, `FNA.dll` | MonoGame / FNA |
| `*.jar`, carpeta `jre/` | Java (libGDX, LWJGL) |
| `*.runtimeconfig.json` sin nada de lo anterior | .NET con motor propio |
| Un solo exe grande sin nada reconocible | Motor propio nativo |

Otras pistas: `strings <ejecutable> | grep -i -E "unity|godot|unreal|gamemaker|sdl|raylib"`, la pantalla de créditos, y la página del juego en SteamDB (pestaña de información, campo de tecnologías detectadas).

## Unreal

El código de juego es C++ nativo y Blueprints. Los assets están en `.pak` (o `.utoc`/`.ucas` en UE5).

- **FModel**: abre los paquetes y exporta modelos, texturas, audio y tablas de datos (`DataTable`, `CurveTable`, que es donde está el balance). Muestra los Blueprints como JSON. Hay que indicarle la versión de Unreal; está en las propiedades del ejecutable. En UE5 suele pedir un archivo de mapeo `.usmap`, que se genera con UE4SS.
- **UE4SS**: se inyecta en el juego, da consola, visor de objetos en vivo y mods en Lua. Genera además las cabeceras C++ de todas las clases, que es el equivalente a los DLL cascarón de IL2CPP.
- Paks cifrados: necesitan una clave AES que está en el ejecutable. Mismo criterio que en Godot: avisar al usuario antes de buscarla.
- Lógica en C++: Ghidra sobre el ejecutable `-Shipping`, apoyándose en las cabeceras de UE4SS.

## GameMaker

Todo está en `data.win`. **UndertaleModTool** lo abre y muestra sprites, salas, objetos y el código GML descompilado, y permite editarlo y guardar. Si el juego se compiló con YYC (hay un exe grande y `data.win` sin código), el GML es nativo y solo queda Ghidra.

## Electron / NW.js

Es una página web empaquetada.

```bash
npx @electron/asar extract resources/app.asar ~/re/<juego>/codigo
```

`package.nw` es un zip. El JavaScript suele estar minificado; un formateador (`npx prettier`) lo hace legible, y si hay archivos `.map` se recupera el código original. Para inspección en vivo, arrancar el ejecutable con `--remote-debugging-port=9222` y conectarse desde Chrome en `chrome://inspect`.

## Ren'Py

`unrpa` extrae los archivos `.rpa` y `unrpyc` descompila los `.rpyc` a `.rpy`, que es el guion y la lógica en texto.

## LÖVE

El `.love` es un zip con Lua en texto. Si está pegado al exe, `unzip` lo abre igual. Si el Lua está compilado (LuaJIT), usar un descompilador de LuaJIT.

## RPG Maker

MV y MZ son JavaScript y JSON en `www/` o en la raíz: se leen directamente. Las versiones antiguas usan archivos `.rgss*a`, que se extraen con un extractor de RGSS.

## MonoGame, FNA y .NET en general

Igual que Unity Mono pero más simple: `ilspycmd -p -o codigo/ <Juego>.dll` (o el `.exe` si es .NET Framework). Los assets `.xnb` se convierten con herramientas de extracción de XNB. Si es .NET compilado con NativeAOT (un solo exe nativo sin DLL), se trata como binario nativo.

## Java

Un `.jar` es un zip de `.class`. **Vineflower** o **CFR** lo descompilan a Java:

```bash
java -jar vineflower.jar juego.jar ~/re/<juego>/codigo
```

Si los nombres están ofuscados (ProGuard), se trabaja renombrando a mano.

## Motor propio nativo

Sin metadata ni formato conocido. El trabajo es:

1. `strings` sobre el ejecutable: revela librerías usadas, nombres de archivos, mensajes de error que identifican funciones.
2. Mirar los archivos de datos con un editor hexadecimal (ImHex). Muchos "formatos propios" son zip, zlib o SQLite con otra extensión; `file` y `binwalk` lo detectan.
3. Ghidra sobre el ejecutable, empezando por las funciones que referencian cadenas interesantes.
4. RenderDoc para los gráficos y Cheat Engine (o PINCE en Linux) para localizar valores en memoria y, desde ahí, el código que los modifica.

Es mucho más lento que cualquier caso anterior. Decírselo al usuario y acotar qué quiere entender antes de empezar.
