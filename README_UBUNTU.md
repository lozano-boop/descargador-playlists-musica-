# Descargar la lista de Spotify desde Ubuntu

El archivo `spotify_ubuntu.zip` incluye este programa, el catálogo de la lista y un script de inicio. La lista incluida es una copia obtenida el 30 de noviembre de 2026, con 1.160 canciones disponibles.

## Preparar Ubuntu

En Ubuntu 24.04 o posterior, instala Python, el módulo de entornos virtuales, `ffmpeg` y `unzip`:

```sh
sudo apt update
sudo apt install python3 python3-venv ffmpeg unzip
```

Si tu Ubuntu usa Python 3.10 por defecto, necesitas Python 3.11 **estable** o posterior. El paquete `python3.11` de Ubuntu 22.04 puede instalar 3.11.0rc1, una versión preliminar que `yt-dlp` actual no acepta. Puedes instalar Python 3.12 estable con [uv](https://docs.astral.sh/uv/getting-started/installation/) sin reemplazar el Python del sistema:

```sh
curl -LsSf https://astral.sh/uv/install.sh -o /tmp/uv-install.sh
sh /tmp/uv-install.sh
"$HOME/.local/bin/uv" python install 3.12
"$HOME/.local/bin/python3.12" --version
```

El script busca automáticamente el nuevo ejecutable en `~/.local/bin`.

Instala [Deno](https://docs.deno.com/runtime/getting_started/installation/) siguiendo su guía oficial. Comprueba que `deno --version` funcione en la terminal. El script también detecta Deno instalado en `~/.deno/bin/deno`.

## Descargar

Descomprime `spotify_ubuntu.zip`, entra en la carpeta extraída y ejecuta:

```sh
bash descargar_ubuntu.sh --hasta 1
bash descargar_ubuntu.sh
```

El primer comando prueba una canción. El segundo recorre el catálogo completo. El script crea `.venv/` e instala `yt-dlp` y su complemento JavaScript la primera vez. Puedes elegir un tramo con `bash descargar_ubuntu.sh --desde 101 --hasta 200`.

Los MP3 se guardan en `canciones_spotify/`. Si se interrumpe, vuelve a ejecutar el mismo comando: los MP3 existentes se omiten. La carpeta `canciones_spotify/` y su `estado.json` deben permanecer junto al script si quieres conservar el progreso.

El programa pausa las solicitudes y se detiene si YouTube limita temporalmente la sesión. En ese caso, espera alrededor de una hora antes de reanudar. Revisa las coincidencias si necesitas una versión concreta de una canción. Descarga únicamente contenido para el que tengas permiso.
