#!/usr/bin/env python3
"""Actualiza el catálogo local de una playlist pública de Spotify."""

import json
from pathlib import Path

from spotapi import PublicPlaylist


PLAYLIST_ID = "6qiDVzt8sllEA83en6RKOG"
DESTINO = Path(__file__).with_name("catalogo_spotify.json")


def main() -> None:
    client = PublicPlaylist(PLAYLIST_ID)
    chunks = client.paginate_playlist()
    tracks = []
    unavailable = []
    total = None
    for chunk in chunks:
        total = chunk["totalCount"]
        for item in chunk["items"]:
            index = len(tracks) + len(unavailable) + 1
            data = item.get("itemV2", {}).get("data", {})
            if data.get("__typename") != "Track":
                unavailable.append(index)
                continue
            tracks.append({
                "index": index,
                "id": data["uri"].rsplit(":", 1)[-1],
                "title": data["name"],
                "artists": [artist["profile"]["name"] for artist in data.get("artists", {}).get("items", [])],
                "duration_ms": (data.get("duration") or {}).get("totalMilliseconds"),
            })

    catalog = {
        "source": f"https://open.spotify.com/playlist/{PLAYLIST_ID}",
        "playlist_id": PLAYLIST_ID,
        "total_items": total,
        "unavailable_indices": unavailable,
        "tracks": tracks,
    }
    DESTINO.write_text(json.dumps(catalog, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Guardadas {len(tracks)} pistas en {DESTINO}; {len(unavailable)} no disponibles.")


if __name__ == "__main__":
    main()
