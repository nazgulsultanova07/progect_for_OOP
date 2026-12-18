import re
from dataclasses import dataclass
from typing import Iterable

class InvalidHexColorError(ValueError):
    """Ошибка формата HEX."""

class PaletteLimitError(ValueError):
    """В палитре допускается от 1 до 10 цветов."""

@dataclass
class Color:
    """Цвет с инкапсулированным преобразованием HEX/RGB."""

    _hex_value: str

    def __post_init__(self):
        if not re.fullmatch(r"#[0-9a-fA-F]{6}", self._hex_value):
            raise InvalidHexColorError(f"Некорректный HEX: {self._hex_value}")
        self._hex_value = self._hex_value.upper()

    @property
    def hex(self) -> str:
        return self._hex_value

    @property
    def rgb(self) -> tuple[int, int, int]:
        value = self._hex_value.lstrip("#")
        return tuple(int(value[i:i + 2], 16) for i in (0, 2, 4))

    def __str__(self):
        return self._hex_value

    def __repr__(self):
        return f"Color('{self._hex_value}')"

    def __eq__(self, other):
        return isinstance(other, Color) and self.hex == other.hex

class ColorPalette(list):
    """Список цветов, проверяющий тип элементов и максимальный размер."""

    def __init__(self, colors: Iterable[Color] = ()):
        values = list(colors)
        if len(values) > 10:
            raise PaletteLimitError("В палитре может быть не более 10 цветов")
        if not all(isinstance(item, Color) for item in values):
            raise TypeError("ColorPalette принимает только объекты Color")
        super().__init__(values)

    def append(self, item):
        if not isinstance(item, Color):
            raise TypeError("Можно добавить только Color")
        if len(self) >= 10:
            raise PaletteLimitError("Достигнут лимит в 10 цветов")
        super().append(item)

def hex_to_rgb(value: str) -> tuple[int, int, int]:
    return Color(value).rgb

def rgb_to_hex(rgb) -> str:
    channels = [max(0, min(255, int(round(float(x))))) for x in rgb]
    return "#{:02X}{:02X}{:02X}".format(*channels)
