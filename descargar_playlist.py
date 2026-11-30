#!/usr/bin/env python3
"""Descarga el audio de una lista de YouTube usando yt-dlp."""

import argparse
import importlib.util
from pathlib import Path
from urllib.parse import parse_qs, urlparse


PLAYLIST = "https://www.youtube.com/playlist?list=PLqvmqnj3qSsKQ_BdUVr_keFSgXRdsxxSi"


def playlist_url(value: str) -> str:
    parsed = urlparse(value)
    if parsed.scheme != "https" or parsed.hostname not in {
        "youtube.com",
        "www.youtube.com",
        "m.youtube.com",
        "music.youtube.com",
    }:
        raise argparse.ArgumentTypeError("Introduce una URL HTTPS de YouTube.")
    playlist_ids = parse_qs(parsed.query).get("list", [])
    if len(playlist_ids) != 1 or not playlist_ids[0]:
        raise argparse.ArgumentTypeError("La URL debe contener el parámetro list.")
    return f"https://www.youtube.com/playlist?list={playlist_ids[0]}"


def build_options(url: str, destination: Path) -> list[str]:
    return [
        "--no-config",
        "--yes-playlist",
        "--no-abort-on-error",
        "--continue",
        "--no-overwrites",
        "--retries", "10",
        "--fragment-retries", "10",
        "--extract-audio",
        "--audio-format", "mp3",
        "--audio-quality", "0",
        "--embed-metadata",
        "--download-archive", str(destination / ".descargados.txt"),
        "--output", str(destination / "%(playlist_index)03d - %(title).180s [%(id)s].%(ext)s"),
        url,
    ]


def main() -> int:
    parser = argparse.ArgumentParser(description="Descarga una lista completa de YouTube como MP3.")
    parser.add_argument("--url", type=playlist_url, default=PLAYLIST, help="URL de otra lista de YouTube")
    parser.add_argument("--salida", type=Path, default=Path("canciones"), help="Carpeta de destino (predeterminado: canciones)")
    args = parser.parse_args()

    if importlib.util.find_spec("yt_dlp") is None:
        parser.error("Falta yt-dlp. Instálalo con: python3 -m pip install 'yt-dlp[default]'")

    destination = args.salida.expanduser().resolve()
    destination.mkdir(parents=True, exist_ok=True)
    print(f"Descargando lista en: {destination}", flush=True)
    from yt_dlp import main as yt_dlp_main

    yt_dlp_main(build_options(args.url, destination))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
