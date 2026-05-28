import csv
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "output"
DASHBOARD = ROOT / "dashboard"


def read_table(name: str) -> list[dict]:
    files = sorted((OUTPUT / name).glob("part-*.csv"))
    if not files:
        raise FileNotFoundError(f"No se encontro CSV para output/{name}")

    with files[0].open(newline="", encoding="utf-8") as file:
        rows = list(csv.DictReader(file))
    return [coerce_row(row) for row in rows]


def coerce_row(row: dict) -> dict:
    result = {}
    for key, value in row.items():
        if value is None:
            result[key] = value
            continue
        value = value.strip()
        if value == "":
            result[key] = value
            continue
        try:
            number = float(value)
            result[key] = int(number) if number.is_integer() else round(number, 4)
        except ValueError:
            result[key] = value
    return result


def build_data() -> dict:
    return {
        "kpis": read_table("kpis_generales")[0],
        "ventas_por_mes": read_table("ventas_por_mes"),
        "ventas_por_fuente": read_table("ventas_por_fuente"),
        "ventas_por_categoria": read_table("ventas_por_categoria"),
        "pareto_clientes_80": read_table("pareto_clientes_80")[0],
        "top_10_ventas": read_table("top_10_ventas"),
        "streaming_kpis": [
            {
                "ruta": "GT-SUR",
                "camiones_activos": 9,
                "toneladas_transportadas": 161.54,
                "velocidad_promedio": 67.60,
                "alertas_retraso": 1,
                "eficiencia_flota_pct": 88.89,
            },
            {
                "ruta": "GT-OCC",
                "camiones_activos": 6,
                "toneladas_transportadas": 97.55,
                "velocidad_promedio": 38.24,
                "alertas_retraso": 4,
                "eficiencia_flota_pct": 33.33,
            },
            {
                "ruta": "GT-NORTE",
                "camiones_activos": 4,
                "toneladas_transportadas": 66.18,
                "velocidad_promedio": 59.61,
                "alertas_retraso": 1,
                "eficiencia_flota_pct": 75.00,
            },
            {
                "ruta": "SV-ORIENTE",
                "camiones_activos": 4,
                "toneladas_transportadas": 87.75,
                "velocidad_promedio": 59.65,
                "alertas_retraso": 0,
                "eficiencia_flota_pct": 100.00,
            },
        ],
        "streaming_events": [
            {
                "camion_id": 51,
                "ruta": "GT-SUR",
                "lat": 14.377991,
                "lon": -90.604408,
                "velocidad_kmh": 33.38,
                "estado": "retrasado",
            },
            {
                "camion_id": 89,
                "ruta": "GT-NORTE",
                "lat": 15.617201,
                "lon": -90.254579,
                "velocidad_kmh": 38.12,
                "estado": "normal",
            },
            {
                "camion_id": 20,
                "ruta": "SV-ORIENTE",
                "lat": 13.701639,
                "lon": -89.199717,
                "velocidad_kmh": 43.48,
                "estado": "normal",
            },
            {
                "camion_id": 78,
                "ruta": "GT-OCC",
                "lat": 14.756175,
                "lon": -91.115894,
                "velocidad_kmh": 20.22,
                "estado": "retrasado",
            },
        ],
    }


def main() -> None:
    data = build_data()
    output = DASHBOARD / "data.js"
    payload = json.dumps(data, ensure_ascii=False, indent=2)
    output.write_text(f"window.RETAILX_DASHBOARD_DATA = {payload};\n", encoding="utf-8")
    print(f"Datos del dashboard generados en {output}")


if __name__ == "__main__":
    main()
