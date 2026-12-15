# Unity con Mono

Es el caso más fácil. El código del juego está en `<Juego>_Data/Managed/Assembly-CSharp.dll` como bytecode .NET, que se descompila a C# casi idéntico al original: nombres de clases, métodos y variables incluidos.

En macOS la carpeta es `<Juego>.app/Contents/Resources/Data/Managed/`.

## Código

Con ILSpy por línea de comandos (igual en los tres sistemas):

```bash
ilspycmd -p -o ~/re/<juego>/codigo "~/re/<juego>/original/Managed/Assembly-CSharp.dll"
```

`-p` genera un proyecto con un archivo `.cs` por clase, que es lo cómodo para buscar con `grep`.

Qué DLL mirar:

- `Assembly-CSharp.dll`: la lógica del juego. Empezar aquí.
- `Assembly-CSharp-firstpass.dll`: plugins y código de terceros que el estudio metió en el proyecto.
- Otros `.dll` con el nombre del estudio o del juego: módulos propios (assembly definitions).
- `UnityEngine.*.dll`, `Unity.*.dll`, `System.*.dll`: motor y librerías. Ignorar.

Para navegar con interfaz gráfica: dnSpyEx (solo Windows, además permite depurar y editar) o ILSpy/AvaloniaILSpy (Linux y macOS).

Si los nombres salen como `a`, `b`, `\u0001`, el código está ofuscado. `de4dot` limpia varios ofuscadores comunes; si no lo reconoce, se trabaja con los nombres rotos y se renombra a mano lo que se va entendiendo.

## Assets y datos

AssetRipper abre la carpeta `<Juego>_Data` y exporta un proyecto de Unity: escenas, prefabs, modelos, texturas, audio y shaders (los shaders salen aproximados, no compilan tal cual).

1. Ejecutar AssetRipper; abre una interfaz en el navegador.
2. File → Open Folder → elegir `<Juego>_Data`.
3. Export → Export All Files → destino `~/re/<juego>/assets`.

Lo más valioso suele ser:

- **ScriptableObjects** (`.asset`): tablas de balance, definiciones de objetos, niveles. Son YAML legible.
- **Prefabs y escenas**: muestran qué scripts lleva cada objeto y con qué valores, que es donde viven muchos números que no están en el código.
- **`StreamingAssets/`**: archivos que el juego lee tal cual (JSON, CSV, vídeo). No hace falta extraer nada, se abren directamente.

El proyecto exportado se puede abrir en la misma versión de Unity que reportó `detect_engine.py`, para ver las escenas armadas.

## Inspección en vivo

BepInEx 5 + UnityExplorer permite ver la jerarquía de objetos, leer y cambiar campos, y ejecutar C# con el juego abierto.

1. Descargar BepInEx 5 (x64) y descomprimirlo en la carpeta del juego, junto al ejecutable.
2. Arrancar el juego una vez y cerrarlo; se crea `BepInEx/plugins/`.
3. Copiar ahí el DLL de UnityExplorer para BepInEx 5 Mono.
4. Arrancar; F7 abre el explorador.

En Linux con Proton, añadir en las opciones de lanzamiento de Steam:
`WINEDLLOVERRIDES="winhttp=n,b" %command%`

Esto sí se instala sobre la carpeta real del juego. Para deshacerlo, borrar `BepInEx/`, `winhttp.dll` y `doorstop_config.ini`, o usar "Verificar integridad de archivos" en Steam.

## Modificar

Un mod es un plugin de BepInEx: una librería .NET que usa Harmony para ejecutar código antes o después de un método del juego, sin tocar sus archivos.

```csharp
[BepInPlugin("com.usuario.mimod", "Mi Mod", "1.0.0")]
public class Plugin : BaseUnityPlugin {
    void Awake() => new Harmony("com.usuario.mimod").PatchAll();
}

[HarmonyPatch(typeof(UpgradeManager), nameof(UpgradeManager.GetCost))]
class CostPatch {
    static void Postfix(ref double __result) => __result *= 0.5;
}
```

El proyecto referencia `BepInEx.dll`, `0Harmony.dll`, `UnityEngine.CoreModule.dll` y `Assembly-CSharp.dll` del propio juego. Se compila con `dotnet build` y el DLL resultante va a `BepInEx/plugins/`.

Parchear con Harmony es preferible a editar `Assembly-CSharp.dll` con dnSpy: sobrevive a las actualizaciones del juego mientras el método exista, y se quita borrando un archivo.
