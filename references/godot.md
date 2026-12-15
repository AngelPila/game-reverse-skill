# Godot

Un juego de Godot es el ejecutable del motor más un paquete `.pck` con todo el proyecto: escenas, scripts y recursos. El `.pck` puede ir como archivo aparte o pegado al final del ejecutable. Si no está cifrado, se recupera un proyecto que abre en el editor.

## Recuperar el proyecto

Con GDRE Tools (gdsdecomp), que tiene versión para Windows, Linux y macOS:

```bash
gdre_tools --headless --recover="~/re/<juego>/original/<juego>.pck" --output="~/re/<juego>/codigo"
```

Si el pck está embebido, pasar el ejecutable en `--recover`. Los nombres de las opciones han cambiado entre versiones; si falla, mirar `gdre_tools --headless --help`. También tiene interfaz gráfica: abrirlo y arrastrar el archivo.

El resultado es un proyecto completo:

- `project.godot`: configuración. La sección `[autoload]` lista los scripts globales, que son el punto de entrada real del juego. `run/main_scene` dice la primera escena.
- `.gd`: scripts GDScript descompilados. En Godot 3 salen casi idénticos al original; en Godot 4 también, salvo comentarios.
- `.tscn` y `.tres`: escenas y recursos en texto. Los datos de balance suelen estar en `.tres`, `.json` o `.csv`.
- Texturas, audio y modelos, convertidos de vuelta a formatos normales cuando es posible.

Leer el log de recuperación: dice la versión exacta del motor y lista lo que no pudo convertir.

Para abrir el proyecto, usar la misma versión de Godot que indica el log (todas están en el archivo de descargas oficial). Con otra versión, el editor intenta migrar el proyecto y rompe cosas.

## Si usa C#

Cuando `detect_engine.py` reporta C#, hay una carpeta `data_<juego>_<plataforma>/` junto al ejecutable con los `.dll` del juego. La lógica está ahí, no en el pck:

```bash
ilspycmd -p -o ~/re/<juego>/codigo/cs "~/re/<juego>/original/data_.../<Juego>.dll"
```

El pck sigue teniendo las escenas y recursos; se recuperan igual con GDRE Tools.

## Si usa GDExtension o módulos nativos

Archivos `.dll`/`.so`/`.dylib` junto al ejecutable, referenciados por un `.gdextension` dentro del proyecto, son código nativo (C++, Rust). Las partes de rendimiento, como generación de mallas de vóxeles, a veces están ahí. Se analizan con Ghidra, sin ayuda de nombres salvo los que la librería exporta para registrarse en Godot.

## Si el pck está cifrado

`detect_engine.py` lo indica, y GDRE Tools falla pidiendo una clave. Godot cifra con AES-256 y la clave (64 caracteres hexadecimales) queda compilada dentro del ejecutable, porque el juego la necesita para arrancar.

```bash
gdre_tools --headless --recover="<juego>.pck" --key=<64 hex> --output="..."
```

Localizar la clave requiere analizar el ejecutable con Ghidra, buscando la función que abre el pck. Antes de hacerlo, decirle al usuario que el estudio cifró el juego a propósito: eso indica que no quiere que se abra, y conviene que el usuario decida si sigue.

## Modificar

Dos caminos:

- **Godot Mod Loader**: si el juego ya lo integra, los mods son carpetas con scripts que extienden los del juego. Es lo limpio.
- **Parche de pck**: Godot carga cualquier `.pck` adicional y sus archivos sustituyen a los originales con la misma ruta. Se edita el proyecto recuperado, se exportan solo los archivos cambiados a un pck nuevo, y se carga con `--main-pack` o desde un script. No reempaquetar y redistribuir el juego entero.

Para inspección en vivo, abrir el proyecto recuperado en el editor y ejecutarlo desde ahí da depurador, árbol de escena remoto y profiler completos.
