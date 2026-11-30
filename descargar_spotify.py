#!/usr/bin/env python3
"""Busca en YouTube y descarga, de una en una, las pistas de una lista Spotify."""

import argparse
from difflib import SequenceMatcher
import importlib.util
import json
from pathlib import Path
import re
import sys
import unicodedata


CATALOG = Path(__file__).with_name("catalogo_spotify.json")
NOISE = {"official", "audio", "video", "lyrics", "lyric", "hd", "hq", "visualizer"}


def normalize(value: str) -> str:
    value = unicodedata.normalize("NFKD", value.casefold())
    value = "".join(char for char in value if not unicodedata.combining(char))
    return " ".join(word for word in re.findall(r"[a-z0-9]+", value) if word not in NOISE)


def safe_name(value: str) -> str:
    return re.sub(r'[<>:"/\\|?*\x00-\x1f]', "_", value).strip(" .")[:100] or "Sin titulo"


def choose_video(track: dict, entries: list[dict]) -> dict | None:
    title = normalize(track["title"])
    artist = normalize(track["artists"][0]) if track["artists"] else ""
    expected = (track.get("duration_ms") or 0) / 1000
    ranked = []
    for entry in entries:
        if not entry or not entry.get("id"):
            continue
        video_title = normalize(entry.get("title") or "")
        uploader = normalize(entry.get("uploader") or "")
        duration = entry.get("duration") or 0
        difference = abs(duration - expected) if expected and duration else 0
        if expected and duration and difference > max(25, expected * 0.15):
            continue
        title_score = SequenceMatcher(None, title, video_title).ratio()
        title_words = set(title.split())
        coverage = len(title_words & set(video_title.split())) / max(1, len(title_words))
        artist_score = 1 if artist and (artist in video_title or artist in uploader) else 0
        score = 0.45 * title_score + 0.35 * coverage + 0.2 * artist_score
        if score >= 0.53:
            ranked.append((score - difference / 2000, entry))
    return max(ranked, key=lambda item: item[0])[1] if ranked else None


def write_state(path: Path, state: dict) -> None:
    temporary = path.with_suffix(".tmp")
    temporary.write_text(json.dumps(state, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    temporary.replace(path)


def is_fatal_environment_error(error: Exception) -> bool:
    message = str(error).lower()
    return "too many open files" in message or "error setting certificate verify locations" in message


def configure_ios_runtime() -> dict:
    """Usa el controlador jsc de a-Shell que evita abrir la app de YouTube."""
    if sys.platform not in {"darwin", "ios"}:
        return {}
    try:
        old_plugin = importlib.util.find_spec("yt_dlp_plugins.extractor.ytjsc") is not None
    except ModuleNotFoundError:
        old_plugin = False
    if old_plugin:
        raise RuntimeError(
            "Desinstala el complemento que abre YouTube: "
            "python3 -m pip uninstall -y yt-dlp-apple-webkit-jsi"
        )
    base = Path(__file__).resolve().parent
    candidates = [base / "yt-dlp-ios.git", base.parent / "yt-dlp-ios.git", Path.home() / "Documents" / "yt-dlp-ios.git"]
    runtime = next((path for path in candidates if (path / "ashell_jsc.py").is_file()), None)
    if runtime is None:
        raise RuntimeError(
            "Falta el controlador de a-Shell. En Documents ejecuta: "
            "lg2 clone https://github.com/yousif-toama/yt-dlp-ios.git"
        )
    sys.path.insert(0, str(runtime))
    import ashell_jsc  # noqa: F401
    import ashell_pot  # noqa: F401
    print("Controlador JavaScript de a-Shell cargado.", flush=True)
    return {"youtube": {"player_client": ["web_safari", "web_embedded", "visionos"]}}


def run(args: argparse.Namespace) -> int:
    from yt_dlp import YoutubeDL

    extractor_args = configure_ios_runtime()
    catalog = json.loads(args.catalogo.read_text(encoding="utf-8"))
    output = args.salida.expanduser().resolve()
    output.mkdir(parents=True, exist_ok=True)
    state_path = output / "estado.json"
    state = json.loads(state_path.read_text(encoding="utf-8")) if state_path.exists() else {"completed": {}, "failed": {}}
    tracks = [track for track in catalog["tracks"] if track["index"] >= args.desde and (args.hasta is None or track["index"] <= args.hasta)]
    if args.solo_listar:
        for track in tracks:
            print(f'{track["index"]:04d}. {", ".join(track["artists"])} - {track["title"]}')
        return 0

    completed = 0
    failed = 0
    with YoutubeDL({
        "format": "bestaudio/best",
        "outtmpl": {"default": str(output / "%(id)s.%(ext)s")},
        "noplaylist": True,
        "continuedl": True,
        "overwrites": False,
        "extractor_args": extractor_args,
        "remote_components": ["ejs:github"],
        "sleep_interval_requests": 0.75,
        "sleep_interval": 10,
        "max_sleep_interval": 20,
        "postprocessors": [{"key": "FFmpegExtractAudio", "preferredcodec": "mp3", "preferredquality": "192"}],
    }) as ydl:
        for track in tracks:
            key = track["id"]
            index = track["index"]
            filename = f'{index:04d} - {safe_name(" & ".join(track["artists"]))} - {safe_name(track["title"])} [{key}]'
            mp3_path = output / (filename + ".mp3")
            if mp3_path.exists():
                print(f"[{index}/{catalog['total_items']}] Ya existe: {track['title']}", flush=True)
                continue
            query = f'{" ".join(track["artists"])} {track["title"]}'
            print(f"[{index}/{catalog['total_items']}] Buscando: {query}", flush=True)
            fatal_error = False
            rate_limited = False
            try:
                ydl.params["quiet"] = True
                ydl.params["no_warnings"] = True
                ydl.params["extract_flat"] = "in_playlist"
                try:
                    result = ydl.extract_info(f"ytsearch5:{query}", download=False)
                finally:
                    ydl.params["quiet"] = False
                    ydl.params["no_warnings"] = False
                    ydl.params.pop("extract_flat", None)
                video = choose_video(track, (result or {}).get("entries") or [])
                if video is None:
                    raise RuntimeError("No se encontró una coincidencia fiable")
                video_url = video.get("webpage_url") or f'https://www.youtube.com/watch?v={video["id"]}'
                ydl.params["outtmpl"]["default"] = str(output / (filename.replace("%", "%%") + ".%(ext)s"))
                ydl.extract_info(video_url, download=True)
                if not mp3_path.exists():
                    raise RuntimeError("La descarga o conversión a MP3 falló")
                state["completed"][key] = {"index": index, "youtube": video_url}
                state["failed"].pop(key, None)
                completed += 1
            except Exception as error:
                state["failed"][key] = {"index": index, "title": track["title"], "error": str(error)}
                print(f"  Error: {error}", flush=True)
                failed += 1
                fatal_error = is_fatal_environment_error(error)
                rate_limited = "rate-limited by youtube" in str(error).lower()
            try:
                write_state(state_path, state)
            except OSError as error:
                if not is_fatal_environment_error(error):
                    raise
                print("a-Shell se quedó sin archivos disponibles. Cierra y vuelve a abrir a-Shell antes de reanudar.", flush=True)
                return 1
            if fatal_error:
                print("Se detuvo por un error del entorno. Cierra y vuelve a abrir a-Shell antes de reanudar.", flush=True)
                break
            if rate_limited:
                print("YouTube limitó temporalmente esta sesión. Espera hasta una hora antes de reanudar.", flush=True)
                break

    print(f"Terminadas ahora: {completed}; fallidas ahora: {failed}. Estado: {state_path}")
    return 1 if failed else 0


def main() -> int:
    parser = argparse.ArgumentParser(description="Descarga una lista Spotify buscando cada canción en YouTube.")
    parser.add_argument("--catalogo", type=Path, default=CATALOG, help="Archivo JSON con las pistas")
    parser.add_argument("--salida", type=Path, default=Path("canciones_spotify"), help="Carpeta de MP3")
    parser.add_argument("--desde", type=int, default=1, help="Primera posición de la lista")
    parser.add_argument("--hasta", type=int, help="Última posición de la lista")
    parser.add_argument("--solo-listar", action="store_true", help="Muestra las pistas sin descargar")
    args = parser.parse_args()
    if not args.catalogo.is_file():
        parser.error(f"No se encuentra {args.catalogo}. Guarda el catálogo junto al programa.")
    if args.desde < 1 or (args.hasta is not None and args.hasta < args.desde):
        parser.error("El rango de posiciones no es válido.")
    if args.solo_listar:
        catalog = json.loads(args.catalogo.read_text(encoding="utf-8"))
        for track in catalog["tracks"]:
            if args.desde <= track["index"] and (args.hasta is None or track["index"] <= args.hasta):
                print(f'{track["index"]:04d}. {", ".join(track["artists"])} - {track["title"]}')
        return 0
    try:
        return run(args)
    except ModuleNotFoundError:
        parser.error("Falta yt-dlp. Instálalo como se indica en README_SPOTIFY.md.")


if __name__ == "__main__":
    raise SystemExit(main())
