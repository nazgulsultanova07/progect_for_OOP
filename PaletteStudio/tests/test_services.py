import unittest
from backend.services.color_service import Color, ColorPalette, InvalidHexColorError
from backend.services.wcag_service import WCAGChecker
from backend.services.export_service import CSSTokenExporter, JSONTokenExporter

class ColorTests(unittest.TestCase):
    def test_hex_to_rgb(self):
        self.assertEqual(Color("#FF0000").rgb, (255, 0, 0))

    def test_invalid_hex(self):
        with self.assertRaises(InvalidHexColorError):
            Color("red")

    def test_palette_rejects_non_color(self):
        with self.assertRaises(TypeError):
            ColorPalette(["#FFFFFF"])

class WcagTests(unittest.TestCase):
    def test_black_white_contrast(self):
        self.assertEqual(WCAGChecker.contrast_ratio("#000000", "#FFFFFF"), 21.0)

    def test_black_white_is_aaa(self):
        self.assertEqual(WCAGChecker.check("#000000", "#FFFFFF")["level"], "AAA")

class ExportTests(unittest.TestCase):
    def test_css_export(self):
        result = CSSTokenExporter().export({"primary": "#FFFFFF"})
        self.assertIn("--primary: #FFFFFF;", result)

    def test_json_export(self):
        self.assertIn('"primary"', JSONTokenExporter().export({"primary": "#FFFFFF"}))

if __name__ == "__main__":
    unittest.main()
