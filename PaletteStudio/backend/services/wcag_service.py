from .color_service import Color

class WCAGChecker:
    """Проверка контрастности по формуле WCAG 2.1."""

    @staticmethod
    def __linearize(channel: int) -> float:
        value = channel / 255
        if value <= 0.04045:
            return value / 12.92
        return ((value + 0.055) / 1.055) ** 2.4

    @classmethod
    def __luminance(cls, hex_color: str) -> float:
        red, green, blue = Color(hex_color).rgb
        r, g, b = (
            cls.__linearize(channel)
            for channel in (red, green, blue)
        )
        return 0.2126 * r + 0.7152 * g + 0.0722 * b

    @classmethod
    def contrast_ratio(
        cls,
        foreground: str,
        background: str,
    ) -> float:
        first = cls.__luminance(foreground)
        second = cls.__luminance(background)
        lighter = max(first, second)
        darker = min(first, second)
        return (lighter + 0.05) / (darker + 0.05)

    @classmethod
    def check(
        cls,
        foreground: str,
        background: str,
    ) -> dict:
        ratio = cls.contrast_ratio(foreground, background)
        return {
            "foreground": foreground.upper(),
            "background": background.upper(),
            "ratio": round(ratio, 2),
            "aa_normal": ratio >= 4.5,
            "aa_large": ratio >= 3,
            "aaa_normal": ratio >= 7,
            "aaa_large": ratio >= 4.5,
            "level": (
                "AAA"
                if ratio >= 7
                else "AA"
                if ratio >= 4.5
                else "Fail"
            ),
        }