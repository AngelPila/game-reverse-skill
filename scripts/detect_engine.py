#!/usr/bin/env python3
"""Detecta el motor de un juego de PC a partir de su carpeta de instalación.

Uso:
    python3 detect_engine.py "/ruta/al/juego"
    python3 detect_engine.py --buscar "nombre"     # busca en las bibliotecas de Steam

Solo lee archivos; no modifica nada. Sin dependencias fuera de la biblioteca estándar.
"""
import os
import re
import struct
import sys
from pathlib import Path

MAX_SCAN = 64 * 1024 * 1024  # no leer más de 64 MB de un binario


# ---------- bibliotecas de Steam ----------

def steam_roots():
    home = Path.home()
    cands = [
        Path(os.environ.get("PROGRAMFILES(X86)", "C:/Program Files (x86)")) / "Steam",
        Path(os.environ.get("PROGRAMFILES", "C:/Program Files")) / "Steam",
        home / ".steam/steam",
        home / ".steam/root",
        home / ".local/share/Steam",
        home / ".var/app/com.valvesoftware.Steam/.local/share/Steam",
        home / "snap/steam/common/.local/share/Steam",
        home / "Library/Application Support/Steam",
    ]
    seen, out = set(), []
    for c in cands:
        try:
            r = c.resolve()
        except OSError:
            continue
        if r.is_dir() and r not in seen:
            seen.add(r)
            out.append(r)
    return out


def steam_libraries():
    libs = []
    for root in steam_roots():
        libs.append(root)
        vdf = root / "steamapps" / "libraryfolders.vdf"
        if vdf.is_file():
            text = vdf.read_text(errors="ignore")
            for m in re.finditer(r'"path"\s+"([^"]+)"', text):
                libs.append(Path(m.group(1).replace("\\\\", "\\")))
    seen, out = set(), []
    for lib in libs:
        common = lib / "steamapps" / "common"
        if common.is_dir() and common not in seen:
            seen.add(common)
            out.append(common)
    return out


def buscar(nombre):
    libs = steam_libraries()
    if not libs:
        print("No encontré ninguna biblioteca de Steam en este equipo.")
        return 1
    clave = re.sub(r"[^a-z0-9]", "", nombre.lower())
    hallados = []
    for common in libs:
        for d in sorted(common.iterdir()):
            if d.is_dir() and clave in re.sub(r"[^a-z0-9]", "", d.name.lower()):
                hallados.append(d)
    if not hallados:
        print(f'Ningún juego instalado coincide con "{nombre}". Bibliotecas revisadas:')
        for c in libs:
            print(f"  {c}")
        return 1
    for d in hallados:
        print(d)
    return 0


# ---------- utilidades ----------

def read_head(path, n=4096):
    try:
        with open(path, "rb") as f:
            return f.read(n)
    except OSError:
        return b""


def file_contains(path, needles):
    """Devuelve el primer needle que aparece en el archivo (lee hasta MAX_SCAN)."""
    try:
        size = min(os.path.getsize(path), MAX_SCAN)
        with open(path, "rb") as f:
            data = f.read(size)
    except OSError:
        return None
    for n in needles:
        if n in data:
            return n
    return None


def walk(root, depth=4):
    root = Path(root)
    base = len(root.parts)
    for dirpath, dirnames, filenames in os.walk(root):
        p = Path(dirpath)
        if len(p.parts) - base >= depth:
            dirnames[:] = []
        yield p, dirnames, filenames


# ---------- Unity ----------

UNITY_VER = re.compile(rb"(\d{4}|[5-9]|6000)\.\d+\.\d+[abfp]\d+")


def detect_unity(root):
    for p, dirs, files in walk(root):
        # Windows/Linux: <Juego>_Data ; macOS: X.app/Contents/Resources/Data
        data_dirs = [p / d for d in dirs if d.endswith("_Data")]
        if p.name == "Resources" and "Data" in dirs and p.parent.name == "Contents":
            data_dirs.append(p / "Data")
        for data in data_dirs:
            marks = ["globalgamemanagers", "data.unity3d", "mainData", "resources.assets"]
            if not any((data / m).exists() for m in marks):
                continue
            version = None
            for m in marks:
                hit = UNITY_VER.search(read_head(data / m, 8192))
                if hit:
                    version = hit.group(0).decode()
                    break
            il2cpp_meta = data / "il2cpp_data" / "Metadata" / "global-metadata.dat"
            managed = data / "Managed" / "Assembly-CSharp.dll"
            info = {"motor": "Unity", "version": version or "no detectada", "datos": str(data)}
            if il2cpp_meta.exists():
                info["variante"] = "IL2CPP"
                info["leer"] = "references/unity-il2cpp.md"
                info["metadata"] = str(il2cpp_meta)
                ga = [x for x in root.rglob("GameAssembly.*")] + [x for x in root.rglob("libil2cpp.so")]
                if ga:
                    info["binario"] = str(ga[0])
            elif managed.exists() or (data / "Managed").is_dir():
                info["variante"] = "Mono"
                info["leer"] = "references/unity-mono.md"
                info["codigo"] = str(data / "Managed")
            else:
                info["variante"] = "no determinada (falta Managed/ y global-metadata.dat)"
                info["leer"] = "references/unity-il2cpp.md"
            mods = [n for n in ("BepInEx", "MelonLoader") if (root / n).exists()]
            if mods:
                info["mods ya instalados"] = ", ".join(mods)
            return info
    return None


# ---------- Godot ----------

def parse_pck_header(buf):
    if len(buf) < 20 or buf[:4] != b"GDPC":
        return None
    fmt, major, minor, patch = struct.unpack_from("<4I", buf, 4)
    info = {"version": f"{major}.{minor}.{patch}", "formato pck": fmt}
    if fmt >= 2 and len(buf) >= 24:
        flags = struct.unpack_from("<I", buf, 20)[0]
        info["cifrado"] = "sí (índice cifrado)" if flags & 1 else "no"
    else:
        info["cifrado"] = "no (formato 3.x; los scripts pueden estar cifrados aparte)"
    return info


def embedded_pck(path):
    """Un ejecutable de Godot con pck embebido termina en: <tamaño uint64><'GDPC'>."""
    try:
        size = os.path.getsize(path)
        with open(path, "rb") as f:
            f.seek(-12, os.SEEK_END)
            tail = f.read(12)
            if tail[8:] != b"GDPC":
                return None
            pck_size = struct.unpack("<Q", tail[:8])[0]
            start = size - 12 - pck_size
            if start < 0:
                return None
            f.seek(start)
            return parse_pck_header(f.read(32))
    except OSError:
        return None


def detect_godot(root):
    exes, pcks = [], []
    for p, dirs, files in walk(root, depth=5):
        for name in files:
            fp = p / name
            low = name.lower()
            if low.endswith(".pck"):
                pcks.append(fp)
            elif low.endswith((".exe", ".x86_64", ".x86", ".arm64")) or (
                p.name == "MacOS" and "." not in name
            ):
                exes.append(fp)
    for pck in pcks:
        info = parse_pck_header(read_head(pck, 32))
        if info:
            info.update({"motor": "Godot", "pck": str(pck)})
            return finish_godot(root, info)
    for exe in exes:
        info = embedded_pck(exe)
        if info:
            info.update({"motor": "Godot", "pck": f"embebido en {exe}"})
            return finish_godot(root, info)
    for exe in exes:
        if file_contains(exe, [b"Godot Engine"]):
            return finish_godot(root, {"motor": "Godot", "version": "no detectada",
                                       "pck": "no encontrado; puede estar embebido con otro formato",
                                       "ejecutable": str(exe)})
    return None


def finish_godot(root, info):
    csharp = [d for d in Path(root).iterdir() if d.is_dir() and d.name.startswith("data_")]
    info["lenguaje"] = "C# (.NET) además de GDScript" if csharp else "GDScript"
    if csharp:
        info["dll de C#"] = str(csharp[0])
    info["leer"] = "references/godot.md"
    return info


# ---------- otros ----------

def detect_others(root):
    root = Path(root)
    names_lower = {}
    for p, dirs, files in walk(root, depth=5):
        for n in files + dirs:
            names_lower.setdefault(n.lower(), p / n)

    def has(n):
        return names_lower.get(n.lower())

    paks = [v for k, v in names_lower.items() if k.endswith((".pak", ".utoc", ".ucas"))]
    if (root / "Engine").is_dir() and paks or any("-shipping" in k for k in names_lower):
        return {"motor": "Unreal Engine", "paquetes": str(paks[0].parent) if paks else "no encontrados",
                "leer": "references/otros-motores.md (Unreal)"}
    for n in ("data.win", "game.unx", "game.ios", "game.droid"):
        if has(n):
            return {"motor": "GameMaker", "datos": str(has(n)),
                    "leer": "references/otros-motores.md (GameMaker)"}
    if has("app.asar") or has("package.nw"):
        return {"motor": "Electron / NW.js (web)", "paquete": str(has("app.asar") or has("package.nw")),
                "leer": "references/otros-motores.md (Electron)"}
    if has("renpy") or any(k.endswith(".rpa") for k in names_lower):
        return {"motor": "Ren'Py", "leer": "references/otros-motores.md (Ren'Py)"}
    if any(k.endswith(".love") for k in names_lower):
        return {"motor": "LÖVE (Lua)", "leer": "references/otros-motores.md (LÖVE)"}
    if any(k.endswith((".rgss3a", ".rgss2a", ".rgssad")) for k in names_lower) or has("rpg_core.js") or has("rmmz_core.js"):
        return {"motor": "RPG Maker", "leer": "references/otros-motores.md (RPG Maker)"}
    for n in ("monogame.framework.dll", "fna.dll", "microsoft.xna.framework.dll"):
        if has(n):
            return {"motor": "MonoGame / FNA / XNA (.NET)", "leer": "references/otros-motores.md (.NET)"}
    jars = [v for k, v in names_lower.items() if k.endswith(".jar")]
    if jars:
        return {"motor": "Java (posible libGDX / LWJGL)", "jar": str(jars[0]),
                "leer": "references/otros-motores.md (Java)"}
    if any(k.endswith(".runtimeconfig.json") for k in names_lower):
        return {"motor": ".NET (motor propio o no reconocido)", "leer": "references/otros-motores.md (.NET)"}
    return None


ANTICHEAT = {
    "easyanticheat": "EasyAntiCheat", "battleye": "BattlEye", "beclient": "BattlEye",
    "vgk.sys": "Vanguard", "denuvo": "Denuvo", "xigncode": "XIGNCODE", "gameguard": "GameGuard",
}


def detect_anticheat(root):
    found = set()
    for p, dirs, files in walk(root, depth=4):
        for n in files + dirs:
            low = n.lower()
            for key, label in ANTICHEAT.items():
                if key in low:
                    found.add(label)
    return sorted(found)


def main(argv):
    if len(argv) >= 3 and argv[1] == "--buscar":
        return buscar(" ".join(argv[2:]))
    if len(argv) != 2 or argv[1] in ("-h", "--help"):
        print(__doc__)
        return 2
    root = Path(argv[1]).expanduser()
    if not root.is_dir():
        print(f"No existe la carpeta: {root}")
        return 1

    info = detect_unity(root) or detect_godot(root) or detect_others(root)
    print(f"Carpeta: {root}")
    if not info:
        print("Motor: desconocido")
        print("Leer: references/otros-motores.md (tabla de identificación manual)")
    else:
        for k in ("motor", "version", "variante"):
            if k in info:
                print(f"{k.capitalize()}: {info[k]}")
        for k, v in info.items():
            if k not in ("motor", "version", "variante", "leer"):
                print(f"{k.capitalize()}: {v}")
        print(f"Leer: {info['leer']}")
    ac = detect_anticheat(root)
    if ac:
        print(f"AVISO: protección detectada: {', '.join(ac)}. Detenerse y avisar al usuario.")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
