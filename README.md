# Descargadores de listas de música

Este repositorio incluye dos programas en Python:

- `descargar_playlist.py` descarga el audio de una lista de YouTube.
- `descargar_spotify.py` recorre el catálogo incluido de una lista de Spotify, busca cada canción en YouTube y descarga una coincidencia. Consulta [las instrucciones para Spotify y a-Shell](README_SPOTIFY.md).

Para usarlo en iPhone, descarga los archivos desde el repositorio y guárdalos en **Archivos → En mi iPhone → a-Shell**. El paquete `spotify_iphone.zip` reúne los archivos necesarios para la lista de Spotify.

Para usarlo en Ubuntu, descarga `spotify_ubuntu.zip` y sigue la [guía de Ubuntu](README_UBUNTU.md).

Para la [segunda lista de Spotify](https://open.spotify.com/playlist/1fM752kWljAz2qQvTRjO7h), usa el paquete separado `spotify_1fM752kWljAz2qQvTRjO7h_ubuntu.zip` y sus [instrucciones](README_LISTA_1fM752kWljAz2qQvTRjO7h.md).

## Lista de YouTube

Descarga el audio de [esta lista](https://www.youtube.com/playlist?list=PLqvmqnj3qSsKQ_BdUVr_keFSgXRdsxxSi) como archivos MP3, numerados según el orden de la lista. Usa [yt-dlp](https://github.com/yt-dlp/yt-dlp), un proyecto de código abierto cuyo repositorio se puede consultar y reutilizar.

## Preparación

Necesitas Python 3.11 o posterior, `ffmpeg` y `ffprobe`. También necesitas un entorno JavaScript compatible para descargar de YouTube; consulta la [guía de yt-dlp](https://github.com/yt-dlp/yt-dlp/wiki/EJS). En Debian/Ubuntu puedes instalar `ffmpeg` y `ffprobe` con `sudo apt install ffmpeg`.

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

## Descargar

```bash
python descargar_playlist.py
```

Los MP3 se guardan en `canciones/`. Para elegir otra carpeta:

```bash
python descargar_playlist.py --salida /ruta/a/mi/musica
```

Para descargar otra lista:

```bash
python descargar_playlist.py --url 'https://www.youtube.com/playlist?list=ID_DE_LA_LISTA'
```

El archivo `.descargados.txt` dentro de la carpeta de salida registra las canciones completadas. Vuelve a ejecutar el mismo comando para continuar sin descargar otra vez las ya registradas. Los vídeos privados, eliminados o bloqueados se omiten y `yt-dlp` indica el motivo en la terminal.

Descarga únicamente contenido para el que tengas permiso y respeta las condiciones aplicables de YouTube.

## En iPhone con a-Shell

Guarda `descargar_playlist.py` en **Archivos → En mi iPhone → a-Shell**. En a-Shell, `cd` abre su carpeta `Documents`; usa `ls` para comprobar que el archivo aparece.

```sh
cd
python3 -m pip install --no-deps -U yt-dlp yt-dlp-ejs yt-dlp-apple-webkit-jsi
python3 descargar_playlist.py
```

La edición actual ejecuta `yt-dlp` dentro del mismo proceso de Python para funcionar con a-Shell. El complemento `yt-dlp-apple-webkit-jsi` ayuda a resolver los desafíos de JavaScript de YouTube en iOS. a-Shell incluye `ffmpeg` y `ffprobe`; si falta alguno, actualiza la aplicación. Mantén a-Shell abierta durante la descarga. Los MP3 aparecerán en **Archivos → En mi iPhone → a-Shell → canciones**.
