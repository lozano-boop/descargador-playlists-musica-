#!/usr/bin/env bash
set -euo pipefail

cd -- "$(dirname -- "${BASH_SOURCE[0]}")"

if [[ -d "$HOME/.local/bin" ]]; then
    export PATH="$HOME/.local/bin:$PATH"
fi
python_bin=""
for candidate in python3 python3.14 python3.13 python3.12 python3.11; do
    if command -v "$candidate" >/dev/null 2>&1 && "$candidate" -c 'import sys; sys.exit(sys.version_info < (3, 11) or sys.version_info.releaselevel != "final")' >/dev/null 2>&1; then
        python_bin="$candidate"
        break
    fi
done
if [[ -z "$python_bin" ]]; then
    echo "No se encontró Python 3.11 estable o posterior. Comprueba con: python3.11 --version" >&2
    echo "Ubuntu 22.04 puede ofrecer Python 3.11.0rc1, que es preliminar e incompatible con yt-dlp actual." >&2
    echo "Instala Python 3.12 estable: https://docs.astral.sh/uv/guides/install-python/" >&2
    exit 1
fi
echo "Usando $("$python_bin" --version)"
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
    if ! "$python_bin" -m venv .venv; then
        echo "No se pudo crear el entorno virtual. Instala el paquete venv correspondiente a $python_bin." >&2
        exit 1
    fi
fi
if ! .venv/bin/python -c 'import yt_dlp, yt_dlp_ejs' >/dev/null 2>&1; then
    .venv/bin/python -m pip install -r requirements.txt
fi

exec .venv/bin/python descargar_spotify.py "$@"
