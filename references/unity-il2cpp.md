# Unity con IL2CPP

Aquí el C# fue convertido a C++ y compilado a código nativo, así que no hay bytecode que descompilar. Pero Unity necesita los nombres para funcionar, y los guarda aparte. Con eso se recupera la estructura completa (clases, campos, firmas de métodos) y se pierde solo el cuerpo de los métodos, que hay que leer en un desensamblador.

Dos archivos importan:

- `GameAssembly.dll` (Windows), `GameAssembly.so` (Linux), `GameAssembly.dylib` (macOS): el código nativo.
- `<Juego>_Data/il2cpp_data/Metadata/global-metadata.dat`: los nombres.

## Paso 1: recuperar la estructura

Con Cpp2IL (un ejecutable, hay versión para los tres sistemas):

```bash
Cpp2IL --game-path "~/re/<juego>/original" --output-to ~/re/<juego>/codigo/dummy
```

Genera DLL "cascarón": se abren con ILSpy igual que en Unity Mono y muestran todas las clases y firmas, con los métodos vacíos. Cada método lleva un atributo con su dirección dentro de `GameAssembly`, que es lo que se usa en el paso 2.

```bash
ilspycmd -p -o ~/re/<juego>/codigo/cs ~/re/<juego>/codigo/dummy/Assembly-CSharp.dll
```

Si Cpp2IL falla con la versión de Unity del juego:

- **Il2CppInspectorRedux**: alternativa mantenida, suele soportar versiones de metadata más nuevas.
- **Il2CppDumper**: el clásico, pero solo llega hasta Unity 2022.2. Uso: `Il2CppDumper GameAssembly.dll global-metadata.dat salida/`.

Antes de pelear con un error, revisar en las notas de la última versión de cada herramienta si soporta la versión de Unity que reportó `detect_engine.py`. Las versiones recientes de Unity cambian el formato de metadata y las herramientas tardan en alcanzarlas.

Con solo este paso ya se entiende mucho: la lista de clases y campos es el diseño del juego. Los assets y ScriptableObjects se extraen con AssetRipper exactamente igual que en Mono (ver `unity-mono.md`, sección "Assets y datos"), y ahí están los datos de balance.

## Paso 2: leer el cuerpo de un método

Solo cuando haga falta saber qué hace una función concreta (una fórmula, un algoritmo).

1. Instalar Ghidra y abrir `GameAssembly`. Dejar que termine el análisis automático; en juegos grandes tarda bastante.
2. Aplicar los nombres: Il2CppDumper genera `ghidra_with_struct.py` e `il2cpp.h`; Il2CppInspectorRedux y Cpp2IL generan scripts equivalentes. Ejecutar el script desde el Script Manager de Ghidra. Sin esto, las funciones se llaman `FUN_180012340` y no se puede trabajar.
3. Ir a la función por su nombre (`Clase$$Metodo`) y leer el pseudocódigo C del descompilador.

Con un servidor MCP de Ghidra, Claude puede hacer este paso directamente (ver `ghidra-con-ia.md`).

Para leerlo:

- El primer parámetro es `this`; el último es un `MethodInfo*` que se ignora.
- Los accesos `*(this + 0x28)` son campos: el offset está en los DLL cascarón (atributo `FieldOffset`) y en `il2cpp.h`.
- Las llamadas a `il2cpp_runtime_class_init` y las comprobaciones de null son ruido del compilador.
- Las constantes numéricas (multiplicadores, exponentes) aparecen tal cual, y suelen ser lo que se busca.

## Paso 3: cuando la metadata está protegida

Si las herramientas dicen que `global-metadata.dat` es inválido, el estudio lo cifró u ofuscó. Es raro en juegos indie. La salida habitual es volcarlo de memoria con el juego corriendo, cuando ya está descifrado. Esto ya es trabajo serio de reversing: avisar al usuario antes de seguir y confirmar que no hay anti-cheat.

## Inspección en vivo y modificar

BepInEx 6 (versión "Unity IL2CPP") funciona aquí. En el primer arranque genera él mismo los ensamblados de interoperabilidad, lo que tarda unos minutos. UnityExplorer tiene compilación para BepInEx 6 IL2CPP.

Un mod se escribe casi igual que en Mono, con dos diferencias: la clase base es `BasePlugin` con método `Load()`, y se referencian los DLL de `BepInEx/interop/` en vez de los del juego.

```csharp
[BepInPlugin("com.usuario.mimod", "Mi Mod", "1.0.0")]
public class Plugin : BasePlugin {
    public override void Load() => new Harmony("com.usuario.mimod").PatchAll();
}
```

MelonLoader es la alternativa a BepInEx y se usa de forma parecida; elegir el que ya use la comunidad de mods del juego, si existe.
