import json
from pathlib import Path

_catalogs = None


def _load():
    global _catalogs
    if _catalogs is None:
        path = Path(__file__).parent / "catalogs.json"
        with open(path, encoding="utf-8") as f:
            _catalogs = json.load(f)
    return _catalogs


def get_catalogs_text() -> str:
    data = _load()
    lines = [
        "CIUDADES:",
        json.dumps(data["cities"], ensure_ascii=False),
        "",
        "COMUNAS (city_id = ciudad padre):",
        json.dumps(data["comunas"], ensure_ascii=False),
        "",
        "BARRIOS (comuna_id = comuna padre):",
        json.dumps(data["neighborhoods"], ensure_ascii=False),
        "",
        "TIPOS DE PROPIEDAD:",
        json.dumps(data["property_types"], ensure_ascii=False),
        "",
        "MÉTODOS DE PAGO:",
        json.dumps(data["payment_methods"], ensure_ascii=False),
    ]
    return "\n".join(lines)
