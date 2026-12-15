# Herramientas

Todas son gratuitas. Descargar siempre desde el repositorio oficial indicado, en la sección Releases. Instalar solo las que pide el motor detectado.

Las herramientas sueltas (un zip con un ejecutable) van a `~/re/tools/` para no mezclarlas con el sistema.

## Para todos los casos

| Herramienta | Para qué | Instalación |
|---|---|---|
| Python 3 | `detect_engine.py` | Windows: `winget install Python.Python.3.12` · Linux: ya viene · macOS: `brew install python` |
| .NET SDK 8+ | ILSpy, compilar mods | Windows: `winget install Microsoft.DotNet.SDK.8` · Linux: `sudo apt install dotnet-sdk-8.0` · macOS: `brew install dotnet` |
| ilspycmd | Descompilar .NET a C# | `dotnet tool install -g ilspycmd` (igual en los tres) |
| Ghidra | Leer código nativo | github.com/NationalSecurityAgency/ghidra · necesita JDK 21: `winget install EclipseAdoptium.Temurin.21.JDK` / `sudo apt install openjdk-21-jdk` / `brew install temurin@21` |
| RenderDoc | Capturar un frame | renderdoc.org · Linux: `sudo apt install renderdoc` |
| ImHex | Editor hexadecimal | github.com/WerWolv/ImHex |

Si no se quiere instalar el SDK de .NET, ilspycmd corre en Docker:

```bash
docker run --rm -v ~/re:/re mcr.microsoft.com/dotnet/sdk:8.0 bash -c \
  "dotnet tool install -g ilspycmd >/dev/null && ~/.dotnet/tools/ilspycmd -p -o /re/<juego>/codigo /re/<juego>/original/Managed/Assembly-CSharp.dll"
```

## Unity

| Herramienta | Repositorio | Notas |
|---|---|---|
| AssetRipper | github.com/AssetRipper/AssetRipper | Binarios para Windows, Linux y macOS. Abre una interfaz web local. |
| Cpp2IL | github.com/SamboyCoding/Cpp2IL | Un ejecutable por sistema. |
| Il2CppInspectorRedux | github.com/LukeFZ/Il2CppInspectorRedux | Alternativa para metadata reciente. |
| Il2CppDumper | github.com/Perfare/Il2CppDumper | Hasta Unity 2022.2. Se ejecuta con `dotnet Il2CppDumper.dll`. |
| dnSpyEx | github.com/dnSpyEx/dnSpy | Solo Windows. En Linux y macOS usar ILSpy / AvaloniaILSpy. |
| BepInEx | github.com/BepInEx/BepInEx | Versión 5 para Mono, 6 para IL2CPP. Elegir x64 salvo juegos muy viejos. |
| UnityExplorer | github.com/yukieiji/UnityExplorer | Fork mantenido; el original está archivado. |
| de4dot | github.com/de4dot/de4dot | Desofuscador .NET. |

## Godot

| Herramienta | Repositorio | Notas |
|---|---|---|
| GDRE Tools | github.com/GDRETools/gdsdecomp | Windows, Linux y macOS. Windows: `winget install GDRETools.gdsdecomp`. |
| Godot (versión exacta) | godotengine.org/download/archive | Para abrir el proyecto recuperado. |
| Godot Mod Loader | github.com/GodotModding/godot-mod-loader | Solo si el juego lo integra. |

## Otros motores

| Motor | Herramienta | Repositorio |
|---|---|---|
| Unreal | FModel | github.com/4sval/FModel (Windows; en Linux con Wine) |
| Unreal | UE4SS | github.com/UE4SS-RE/RE-UE4SS |
| GameMaker | UndertaleModTool | github.com/UnderminersTeam/UndertaleModTool |
| Electron | asar | `npx @electron/asar` (necesita Node) |
| Ren'Py | unrpyc, unrpa | github.com/CensoredUsername/unrpyc · `pip install unrpa` |
| Java | Vineflower | github.com/Vineflower/vineflower |

## Memoria en vivo

| Sistema | Herramienta |
|---|---|
| Windows | Cheat Engine (cheatengine.org; en el instalador, rechazar el software adicional que ofrece) |
| Linux | PINCE (github.com/korcankaraokcu/PINCE) o `sudo apt install scanmem gameconqueror` |
| macOS | Bit Slicer (github.com/zorgiepoo/Bit-Slicer) |

## Dónde está cada cosa

**Juegos de Steam**

| Sistema | Ruta |
|---|---|
| Windows | `C:\Program Files (x86)\Steam\steamapps\common\<Juego>` |
| Linux | `~/.local/share/Steam/steamapps/common/<Juego>` (Flatpak: `~/.var/app/com.valvesoftware.Steam/...`) |
| macOS | `~/Library/Application Support/Steam/steamapps/common/<Juego>` |

Las bibliotecas en otros discos están listadas en `steamapps/libraryfolders.vdf`; `detect_engine.py --buscar` ya las recorre.

**Partidas guardadas**

| Motor | Windows | Linux | macOS |
|---|---|---|---|
| Unity | `%USERPROFILE%\AppData\LocalLow\<Estudio>\<Juego>` | `~/.config/unity3d/<Estudio>/<Juego>` | `~/Library/Application Support/<Estudio>/<Juego>` |
| Godot | `%APPDATA%\Godot\app_userdata\<Juego>` | `~/.local/share/godot/app_userdata/<Juego>` | `~/Library/Application Support/Godot/app_userdata/<Juego>` |
| Unreal | `%LOCALAPPDATA%\<Juego>\Saved` | igual, dentro del prefijo de Proton | `~/Library/Application Support/<Juego>` |

Un juego de Windows corriendo en Linux con Proton guarda dentro de su prefijo: `steamapps/compatdata/<appid>/pfx/drive_c/users/steamuser/...`, con las rutas de Windows de la tabla.

Si el juego usa Steam Cloud, también hay copia en `Steam/userdata/<id de usuario>/<appid>/remote/`.

En Unity, `PlayerPrefs` no es un archivo en Windows: está en el registro, en `HKCU\Software\<Estudio>\<Juego>`.

Hacer copia de la partida antes de editarla.
