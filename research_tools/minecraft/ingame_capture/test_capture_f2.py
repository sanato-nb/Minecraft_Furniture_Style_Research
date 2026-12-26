import io
import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
from PIL import Image
from capture_f2 import collect, inspect_png


def png(size=(16, 12)):
    mem = io.BytesIO()
    Image.new("RGB", size, "brown").save(mem, format="PNG")
    return mem.getvalue()


class CaptureTests(unittest.TestCase):
    def test_png_integrity(self):
        self.assertEqual(len(inspect_png(png(), (16,12))), 64)
        with self.assertRaises(ValueError):
            inspect_png(png(), (1024,684))
        with self.assertRaises(Exception):
            inspect_png(b"not png", (16,12))

    def test_native_file_collection_simulated(self):
        with tempfile.TemporaryDirectory() as tmp, patch.dict(os.environ, {"DISPLAY": ":99"}):
            root = Path(tmp)
            game = root / "game"
            shots = game / "screenshots"
            shots.mkdir(parents=True)
            (shots / "old.png").write_bytes(png())
            def control(*args):
                if args[0] == "getwindowpid": return "42"
                if args[0] == "getwindowfocus": return "100"
                if args[0] == "key": (shots/"new.png").write_bytes(png())
                return ""
            out = root/"case"
            report = collect(game,out,"chair_01",100,42,16,12,5,control)
            self.assertEqual((out/"chair_01.png").read_bytes(), (shots/"new.png").read_bytes())
            self.assertFalse(report["world_state_verified"])
            self.assertFalse(report["visual_quality_approved"])
            self.assertTrue((shots/"old.png").exists())
            with self.assertRaises(FileExistsError):
                collect(game,out,"chair_01",100,42,16,12,5,control)

    def test_wrong_window_and_ambiguous_capture(self):
        with tempfile.TemporaryDirectory() as tmp, patch.dict(os.environ, {"DISPLAY": ":99"}):
            root=Path(tmp); game=root/"game"; shots=game/"screenshots"; shots.mkdir(parents=True)
            with self.assertRaises(ValueError):
                collect(game,root/"out","chair",100,42,16,12,2,lambda *a:"99")
            def control(*args):
                if args[0]=="getwindowpid": return "42"
                if args[0]=="getwindowfocus": return "100"
                if args[0]=="key":
                    (shots/"a.png").write_bytes(png())
                    (shots/"b.png").write_bytes(png())
                return ""
            with self.assertRaises(ValueError):
                collect(game,root/"out","chair",100,42,16,12,2,control)
            self.assertFalse((root/"out").exists())


if __name__ == "__main__":
    unittest.main()
