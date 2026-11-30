# Descarga de la lista de Spotify

Este paquete contiene las pistas de [Favoritas de la radio](https://open.spotify.com/playlist/6qiDVzt8sllEA83en6RKOG) y un programa que busca cada una en YouTube y descarga una coincidencia como MP3. El catálogo se obtuvo de Spotify el 30 de noviembre de 2026: 1.161 posiciones, de las cuales Spotify devolvió 1.160 canciones y una no disponible.

**Archivos para el iPhone:** `descargar_spotify.py` y `catalogo_spotify.json`. Deben estar juntos en la misma carpeta. También se ofrece `spotify_iphone.zip` con ambos.

## Usar en a-Shell

En **Archivos → En mi iPhone → a-Shell**, guarda los dos archivos. Primero sigue los pasos de **Evitar que se abra la app de YouTube** más abajo. Después, en a-Shell:

```sh
cd
ls
python3 descargar_spotify.py --solo-listar --hasta 5
python3 descargar_spotify.py --hasta 1
python3 descargar_spotify.py
```

Si los guardaste en una subcarpeta, entra primero con `cd NOMBRE_DE_CARPETA`. Ya tienes instalados `yt-dlp` y `yt-dlp-ejs` de la preparación anterior. Si faltan:

```sh
python3 -m pip install --no-deps -U yt-dlp yt-dlp-ejs
```

### Evitar que se abra la app de YouTube

El complemento `yt-dlp-apple-webkit-jsi` puede abrir la app de YouTube durante cada búsqueda. Esta versión del programa utiliza en su lugar el controlador `jsc` del proyecto [yt-dlp-ios](https://github.com/yousif-toama/yt-dlp-ios). Ejecuta una vez en a-Shell, desde `Documents`:

```sh
cd
python3 -m pip uninstall -y yt-dlp-apple-webkit-jsi
lg2 clone https://github.com/yousif-toama/yt-dlp-ios.git
ls yt-dlp-ios.git
```

Después vuelve a ejecutar `python3 descargar_spotify.py --hasta 1` y comprueba que a-Shell permanezca abierta. El programa detecta el controlador en `Documents/yt-dlp-ios.git`. Mantén `yt-dlp` y `yt-dlp-ejs` instalados.

Los MP3 se guardan en `canciones_spotify/`. El programa procesa una canción a la vez, registra aciertos y errores en `canciones_spotify/estado.json` y omite los MP3 existentes al volver a ejecutarlo. Mantén a-Shell abierta durante la descarga. Para descargar solo un tramo, usa `--desde 101 --hasta 200`.

### Si aparece «Too many open files»

La versión actual reutiliza una sola sesión de `yt-dlp` y se detiene si a-Shell se queda sin archivos disponibles. Cierra a-Shell por completo, vuelve a abrirla y sustituye **solo** `descargar_spotify.py` por la versión más reciente de este repositorio. Conserva `canciones_spotify/` y `estado.json`; después ejecuta `python3 descargar_spotify.py`. Los MP3 existentes se omiten automáticamente. El error de certificado `curl (77)` puede aparecer como consecuencia del mismo agotamiento; si reaparece nada más abrir a-Shell, comprueba que la aplicación esté actualizada.

### Si YouTube limita temporalmente la sesión

Si aparece «The current session has been rate-limited by YouTube», deja de intentar descargas y espera hasta una hora antes de reanudar. La versión actual se detiene al detectar ese mensaje y aplica las pausas recomendadas por `yt-dlp`: 0,75 segundos entre solicitudes y entre 10 y 20 segundos antes de cada descarga. Estas pausas reducen las solicitudes seguidas, pero no garantizan que YouTube retire el límite. Ejecuta de nuevo `python3 descargar_spotify.py` tras la espera; conservará los MP3 existentes e intentará las canciones pendientes.

La selección automática usa título, artista y duración. Revísala si necesitas una versión específica; algunas pistas pueden no tener una coincidencia fiable. Si falta `ffmpeg` o la conversión falla, actualiza a-Shell. Una lista de 1.160 archivos puede ocupar varios gigabytes.

## Actualizar el catálogo desde un ordenador

El catálogo incluido es una copia de la lista. Para reflejar cambios posteriores, usa `actualizar_catalogo_spotify.py` en un ordenador con acceso a Spotify:

```sh
python3 -m pip install 'spotapi==1.2.8' pymongo redis
python3 actualizar_catalogo_spotify.py
```

Después copia el nuevo `catalogo_spotify.json` al iPhone. El código de las herramientas utilizadas se puede consultar en [yt-dlp](https://github.com/yt-dlp/yt-dlp), [SpotAPI](https://github.com/Aran404/SpotAPI) y [yt-dlp-apple-webkit-jsi](https://github.com/grqz/yt-dlp-apple-webkit-jsi).

Descarga únicamente contenido para el que tengas permiso.
