# game-reverse: skill de Claude Code para ingeniería inversa de juegos

Guía a Claude para entender cómo está hecho un juego de PC que tienes instalado: detecta el motor, recupera código y assets con herramientas gratuitas y deja notas de cómo funciona. Sirve en Windows, Linux y macOS.

Motores: Unity (Mono e IL2CPP), Godot, Unreal, GameMaker, Electron, Ren'Py, LÖVE, RPG Maker, MonoGame/FNA, Java.

## Instalar

Linux y macOS:

```bash
git clone https://github.com/AngelPila/game-reverse-skill ~/.claude/skills/game-reverse
```

Windows (PowerShell):

```powershell
git clone https://github.com/AngelPila/game-reverse-skill "$env:USERPROFILE\.claude\skills\game-reverse"
```

Requisitos: Claude Code y Python 3. El resto de herramientas se instala según el motor del juego; están en `references/herramientas.md`.

## Usar

Pídele a Claude, por ejemplo:

- "hazle ingeniería inversa a DeCube"
- "cómo está hecho este juego: <link de Steam>"
- "saca los datos de balance de <juego>"

El detector de motor también funciona solo:

```bash
python3 scripts/detect_engine.py --buscar "nombre del juego"
python3 scripts/detect_engine.py "/ruta/a/la/carpeta/del/juego"
```

## Contenido

```
SKILL.md                    pasos y límites (lo que lee Claude)
scripts/detect_engine.py    encuentra el juego e identifica motor, versión y variante
references/                 una guía por motor, Ghidra con IA, instalación de herramientas y rutas
```

## Límites

Para aprender y hacer mods sobre juegos que tienes. No sirve para quitar DRM, hacer trampas en línea ni redistribuir código o assets ajenos.
