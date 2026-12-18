import json

class BaseTokenExporter:
    """Базовый экспортёр. Наследники переопределяют export()."""

    def export(self, tokens: dict) -> str:
        raise NotImplementedError("Метод export должен быть переопределён")

class CSSTokenExporter(BaseTokenExporter):
    def export(self, tokens: dict) -> str:
        lines = [":root {"]
        for name, value in tokens.items():
            lines.append(f"  --{name.replace('_', '-')}: {value};")
        lines.append("}")
        return "\n".join(lines)

class JSONTokenExporter(BaseTokenExporter):
    def export(self, tokens: dict) -> str:
        return json.dumps(tokens, ensure_ascii=False, indent=2)

def make_tokens(colors: list[str]) -> dict:
    names = ["primary", "secondary", "accent", "surface", "background",
             "text", "success", "warning", "danger", "muted"]
    return {names[index]: color for index, color in enumerate(colors)}