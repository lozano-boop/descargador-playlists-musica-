# Nueva lista de Spotify para Ubuntu

Este paquete contiene una copia del catálogo de [esta lista de Spotify](https://open.spotify.com/playlist/1fM752kWljAz2qQvTRjO7h), obtenida el 1 de diciembre de 2026: 2.182 posiciones, 2.181 canciones y una entrada no disponible.

Descomprime `spotify_1fM752kWljAz2qQvTRjO7h_ubuntu.zip` en una **carpeta nueva**. Instala Python 3.11 estable o posterior, `ffmpeg` y Deno como se explica en la [guía de Ubuntu](README_UBUNTU.md) del repositorio. Después ejecuta desde la carpeta extraída:

```sh
bash descargar_ubuntu.sh --solo-listar --hasta 5
bash descargar_ubuntu.sh --hasta 1
bash descargar_ubuntu.sh
```

Los MP3 se guardan en `canciones_spotify/` dentro de esta carpeta. El programa omite los MP3 ya existentes al reanudar, pausa las solicitudes y se detiene si YouTube limita temporalmente la sesión.

Si quieres guardarlos en una carpeta de la USB que **te pertenezca**, puedes pasar `--salida /media/lozano/writable/Musica`. La lista completa puede ocupar varios gigabytes y reducir el espacio disponible para la persistencia de Ubuntu.

La búsqueda automática puede elegir una versión distinta de la que escuchas en Spotify. Revisa las coincidencias importantes y descarga únicamente contenido para el que tengas permiso.
