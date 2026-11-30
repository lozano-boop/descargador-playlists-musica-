#!/usr/bin/env bash
set -euo pipefail

cd -- "$(dirname -- "${BASH_SOURCE[0]}")"

if ! command -v python3 >/dev/null 2>&1; then
    echo "Falta Python 3.11 o posterior. En Ubuntu 24.04: sudo apt install python3 python3-venv" >&2
    exit 1
fi
if ! python3 -c 'import sys; sys.exit(sys.version_info < (3, 11))'; then
    echo "Este descargador necesita Python 3.11 o posterior. Ubuntu 24.04 ya lo incluye." >&2
    exit 1
fi
if ! command -v ffmpeg >/dev/null 2>&1 || ! command -v ffprobe >/dev/null 2>&1; then
    echo "Faltan ffmpeg o ffprobe. Instálalos con: sudo apt install ffmpeg" >&2
    exit 1
fi
if ! command -v deno >/dev/null 2>&1 && [[ -x "$HOME/.deno/bin/deno" ]]; then
    export PATH="$HOME/.deno/bin:$PATH"
fi
if ! command -v deno >/dev/null 2>&1; then
    echo "Falta Deno, necesario para YouTube. Instálalo desde https://docs.deno.com/runtime/getting_started/installation/" >&2
    exit 1
fi

if [[ ! -x .venv/bin/python ]]; then
    if ! python3 -m venv .venv; then
        echo "No se pudo crear el entorno virtual. Instala python3-venv y vuelve a intentarlo." >&2
        exit 1
    fi
fi
if ! .venv/bin/python -c 'import yt_dlp, yt_dlp_ejs' >/dev/null 2>&1; then
    .venv/bin/python -m pip install -r requirements.txt
fi

exec .venv/bin/python descargar_spotify.py "$@"
