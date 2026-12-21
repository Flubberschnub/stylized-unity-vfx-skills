"""Run from the repository root with python -B -m unittest discover -s tests."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from PIL import Image

REPO = Path(__file__).resolve().parents[1]
SCRIPTS = REPO / "skills" / "stylized-unity-vfx" / "scripts"


class VfxTools(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)

    def cli(self, *args, error=None):
        script, *params = args
        result = subprocess.run([sys.executable, "-B", str(SCRIPTS / script), *map(str, params)],
                                cwd=self.root, text=True, capture_output=True)
        self.assertEqual(result.returncode, 2 if error else 0, result.stderr)
        if error:
            self.assertIn(error, result.stderr)
        return result.stdout

    def test_claude_code_copy_is_current(self):
        result = subprocess.run([sys.executable, "-B", str(REPO / "tools" / "sync_claude_code.py"), "--check"],
                                text=True, capture_output=True)
        self.assertEqual(result.returncode, 0, result.stderr)

    def test_pressure_replay(self):
        sheets = []
        for i, seed in enumerate((17, 29, 43, 17)):
            path = self.root / f"wave{i}.png"
            report = json.loads(self.cli("flipbook.py", "pressure", path, "--seed", seed))
            self.assertEqual((report["columns"], report["rows"]), (4, 3))
            self.assertEqual(report["distinct_drawings"], 11)
            self.assertFalse(report["touches_cell_edge"])
            with Image.open(path) as sheet:
                self.assertIsNone(sheet.crop((768, 512, 1024, 768)).getbbox())
                sheets.append(sheet.tobytes())
        self.assertEqual(len(set(sheets[:3])), 3)
        self.assertEqual(sheets[0], sheets[3])

    def test_return_to_an_earlier_pose(self):
        sheet = Image.new("RGB", (96, 32), "white")
        sheet.paste("red", (32, 0, 64, 32))
        sheet.save(self.root / "aba.png")
        result = self.cli("flipbook.py", "check", "aba.png", "--columns", 3, "--rows", 1)
        self.assertEqual(json.loads(result)["distinct_drawings"], 2)

    def test_same_crop_and_frame_numbers_for_all_casts(self):
        names = ["first", "second", "third", "repeat"]
        colors = [10, 20, 30, 10]
        for name, color in zip(names, colors):
            folder = self.root / name
            folder.mkdir()
            for n in (2, 9):
                frame = Image.new("RGB", (180, 96))
                frame.paste((color, n, 0), (10, 10, 138, 90))
                frame.save(folder / f"shot{n:03d}.png")
        args = ["measure.py", "seeds", *names, "--frame", 9, "--frame", 2]
        self.cli(*args, "--crop", 10, 10, 128, 80, "-o", "grid.png")
        with Image.open(self.root / "grid.png") as grid:
            self.assertEqual(grid.size, (264, 416))
            for row, color in enumerate(colors):
                for col, n in enumerate((2, 9)):
                    self.assertEqual(grid.getpixel((132 * col + 2, 104 * row + 22)), (color, n, 0))
        self.cli(*args, "--frame", 8, "-o", "missing.png", error="Missing frames")
        self.cli(*args, "--crop", 0, 0, 180, 97, "-o", "bad.png", error="inside")
        self.cli("measure.py", "tones", "first/shot002.png", "first", "--tone", "hot=#FFFFFF",
                 "--film-region", "rect:0,0,180,113", error="inside")


if __name__ == "__main__":
    unittest.main()
