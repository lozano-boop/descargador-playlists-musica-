"""Prueba local del ciclo de descarga sin acceder a YouTube."""

import argparse
import json
from pathlib import Path
import sys
import tempfile
import types
import unittest
from unittest.mock import patch

import descargar_spotify


class DownloaderLifecycleTest(unittest.TestCase):
    def test_stops_when_youtube_rate_limits_session(self):
        searches = []

        class FakeYoutubeDL:
            def __init__(self, params):
                self.params = params

            def __enter__(self):
                return self

            def __exit__(self, *_args):
                pass

            def extract_info(self, url, download=False):
                searches.append(url)
                raise RuntimeError("The current session has been rate-limited by YouTube for up to an hour")

        fake_module = types.ModuleType("yt_dlp")
        fake_module.YoutubeDL = FakeYoutubeDL
        with tempfile.TemporaryDirectory() as root, patch.dict(sys.modules, {"yt_dlp": fake_module}):
            root = Path(root)
            catalog = root / "catalog.json"
            catalog.write_text(json.dumps({"total_items": 3, "tracks": [
                {"index": i, "id": str(i), "title": f"Song {i}", "artists": ["Artist"]}
                for i in range(1, 4)
            ]}), encoding="utf-8")
            args = argparse.Namespace(catalogo=catalog, salida=root / "songs", desde=1, hasta=None, solo_listar=False)
            self.assertEqual(descargar_spotify.run(args), 1)
            self.assertEqual(len(searches), 1)
            state = json.loads((args.salida / "estado.json").read_text(encoding="utf-8"))
            self.assertEqual(list(state["failed"]), ["1"])

    def test_stops_after_file_descriptor_exhaustion(self):
        searches = []

        class FakeYoutubeDL:
            def __init__(self, params):
                self.params = params

            def __enter__(self):
                return self

            def __exit__(self, *_args):
                pass

            def extract_info(self, url, download=False):
                searches.append(url)
                raise OSError(24, "Too many open files")

        fake_module = types.ModuleType("yt_dlp")
        fake_module.YoutubeDL = FakeYoutubeDL
        with tempfile.TemporaryDirectory() as root, patch.dict(sys.modules, {"yt_dlp": fake_module}):
            root = Path(root)
            catalog = root / "catalog.json"
            catalog.write_text(json.dumps({"total_items": 3, "tracks": [
                {"index": i, "id": str(i), "title": f"Song {i}", "artists": ["Artist"]}
                for i in range(1, 4)
            ]}), encoding="utf-8")
            args = argparse.Namespace(catalogo=catalog, salida=root / "songs", desde=1, hasta=None, solo_listar=False)
            self.assertEqual(descargar_spotify.run(args), 1)
            self.assertEqual(len(searches), 1)
            state = json.loads((args.salida / "estado.json").read_text(encoding="utf-8"))
            self.assertEqual(list(state["failed"]), ["1"])

    def test_reuses_one_session_for_multiple_songs(self):
        sessions = []

        class FakeYoutubeDL:
            def __init__(self, params):
                self.params = params
                sessions.append(self)

            def __enter__(self):
                return self

            def __exit__(self, *_args):
                pass

            def extract_info(self, url, download=False):
                if url.startswith("ytsearch5:"):
                    assert self.params.get("extract_flat") == "in_playlist"
                    return {"entries": [{"id": "video", "title": url[10:], "uploader": "Artist"}]}
                if download:
                    assert self.params.get("extract_flat") is None
                    template = self.params["outtmpl"]
                    if isinstance(template, dict):
                        template = template["default"]
                    Path(template.replace(".%(ext)s", ".mp3")).write_bytes(b"mp3")
                return {"id": "video"}

        fake_module = types.ModuleType("yt_dlp")
        fake_module.YoutubeDL = FakeYoutubeDL
        with tempfile.TemporaryDirectory() as root, patch.dict(sys.modules, {"yt_dlp": fake_module}):
            root = Path(root)
            catalog = root / "catalog.json"
            catalog.write_text(json.dumps({"total_items": 3, "tracks": [
                {"index": i, "id": str(i), "title": f"Song {i}", "artists": ["Artist"]}
                for i in range(1, 4)
            ]}), encoding="utf-8")
            args = argparse.Namespace(catalogo=catalog, salida=root / "songs", desde=1, hasta=None, solo_listar=False)
            self.assertEqual(descargar_spotify.run(args), 0)
            self.assertEqual(len(list(args.salida.glob("*.mp3"))), 3)
            self.assertEqual(len(sessions), 1)
            self.assertEqual(sessions[0].params["sleep_interval_requests"], 0.75)
            self.assertEqual(sessions[0].params["sleep_interval"], 10)
            self.assertEqual(sessions[0].params["max_sleep_interval"], 20)


if __name__ == "__main__":
    unittest.main()
