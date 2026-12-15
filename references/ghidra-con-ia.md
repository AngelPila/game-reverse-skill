# Ghidra manejado por Claude (MCP)

Solo hace falta cuando hay que leer código nativo: Unity IL2CPP (paso 2), C++ de Unreal, GDExtension de Godot, GameMaker con YYC o un motor propio. Para Unity Mono, Godot con GDScript y los demás casos con código recuperable no aporta nada.

Un servidor MCP de Ghidra deja que Claude pida el pseudocódigo de una función, siga quién la llama, busque cadenas y renombre funciones y variables, sin que el usuario copie y pegue desde la interfaz. Es lo que vuelve practicable leer un `GameAssembly` de miles de funciones.

## Cuál usar

| Repositorio | Cuándo |
|---|---|
| `cyberkaida/reverse-engineering-assistant` (ReVa) | Opción por defecto. Activo desde 2023, funciona dentro de Ghidra y en modo headless, y está pensado para respuestas cortas que caben en contexto. |
| `bethington/ghidra-mcp` | Si se quiere más control: más de 200 herramientas, operaciones por lotes, modo headless y despliegue con Docker. |
| `LaurieWired/GhidraMCP` | El más conocido y el más simple; menos herramientas. |
| `sai2fast/zword` | Descompilador propio, sin Ghidra, hecho para agentes. Muy nuevo (diciembre de 2026): probarlo como segunda opinión, no como única fuente. |
| `zhuyansen/awesome-ai-reverse-engineering` | No es una herramienta: es un índice para buscar puentes a IDA, radare2, x64dbg o Frida si hicieran falta. |

Seguir las instrucciones de instalación del README de cada repositorio: cambian con frecuencia y dependen de la versión de Ghidra. Instalar la versión de Ghidra que el README indique como soportada.

Estos servidores ejecutan código en el equipo y leen los binarios que se les pasen. Instalar solo desde el repositorio oficial, revisar qué permisos pide, y preferir el modo Docker cuando exista.

## Cómo trabajar

1. Cargar el binario en Ghidra y esperar al análisis automático.
2. En Unity IL2CPP, aplicar primero el script de nombres (ver `unity-il2cpp.md`, paso 2). Sin nombres, el agente gasta el contexto adivinando qué es cada función.
3. Empezar por una pregunta concreta ("cómo se calcula el costo de una mejora") y por la función que la responde, localizada por nombre o por una cadena. Pedir funciones de una en una; un binario entero no cabe.
4. Renombrar en Ghidra lo que se va entendiendo. El trabajo queda guardado en el proyecto y la siguiente sesión parte de ahí.
5. Lo que el descompilador muestra es una reconstrucción. Anotar en NOTAS.md las fórmulas con la dirección de la función, y comprobar las importantes contra el juego en ejecución.
