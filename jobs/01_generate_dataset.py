import argparse
import csv
import json
import random
from datetime import datetime, timedelta
from pathlib import Path
from xml.etree.ElementTree import Element, ElementTree, SubElement

PRODUCTS = [
    ("Laptop Pro 14", "Computadoras", 8500),
    ("Mouse Gamer X", "Accesorios", 180),
    ("Teclado Mecanico", "Accesorios", 450),
    ("Monitor 24", "Monitores", 1250),
    ("Audifonos BT", "Audio", 320),
    ("Silla Ergonomica", "Muebles", 1600),
    ("SSD 1TB", "Almacenamiento", 650),
    ("USB 64GB", "Almacenamiento", 75),
    ("Impresora Laser", "Impresion", 1450),
    ("Router WiFi 6", "Redes", 700),
]
COUNTRIES = ["Guatemala", "Mexico", "Estados Unidos", "El Salvador", "Honduras"]
CHANNELS = ["Tienda", "Web", "App", "Marketplace"]
PAYMENTS = ["Tarjeta", "Efectivo", "Transferencia", "PayPal"]
RAW_DIR = Path("data/raw")


def make_sale(sale_id: int) -> dict:
    product, category, base_price = random.choice(PRODUCTS)
    quantity = random.randint(1, 8)
    price = round(base_price * random.uniform(0.85, 1.20), 2)
    date = datetime(2025, 1, 1) + timedelta(days=random.randint(0, 500))

    return {
        "id_venta": sale_id,
        "fecha": date.strftime("%Y-%m-%d"),
        "id_cliente": random.randint(1, 120000),
        "pais": random.choice(COUNTRIES),
        "sucursal": f"Sucursal-{random.randint(1, 30)}",
        "producto": product,
        "categoria": category,
        "cantidad": quantity,
        "precio_unitario": price,
        "canal": random.choice(CHANNELS),
        "metodo_pago": random.choice(PAYMENTS),
    }


def split_counts(rows: int) -> tuple[int, int, int]:
    csv_rows = int(rows * 0.60)
    json_rows = int(rows * 0.25)
    xml_rows = rows - csv_rows - json_rows
    return csv_rows, json_rows, xml_rows


def write_csv(start_id: int, rows: int) -> None:
    path = RAW_DIR / "erp_pos_sales.csv"
    with path.open("w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=list(make_sale(0).keys()))
        writer.writeheader()
        for sale_id in range(start_id, start_id + rows):
            writer.writerow(make_sale(sale_id))
    print(f"Fuente CSV generada: {path} con {rows:,} registros")


def write_json(start_id: int, rows: int) -> None:
    path = RAW_DIR / "web_api_sales.json"
    with path.open("w", encoding="utf-8") as file:
        for sale_id in range(start_id, start_id + rows):
            sale = make_sale(sale_id)
            sale["event_id"] = f"web-{sale_id}"
            sale["session_id"] = f"sess-{random.randint(1, 500000)}"
            file.write(json.dumps(sale, ensure_ascii=False) + "\n")
    print(f"Fuente JSON generada: {path} con {rows:,} registros")


def write_xml(start_id: int, rows: int) -> None:
    path = RAW_DIR / "iot_gps_sales.xml"
    root = Element("ventas")
    for sale_id in range(start_id, start_id + rows):
        sale = make_sale(sale_id)
        sale["device_id"] = f"gps-{random.randint(1, 2500)}"
        sale["latitud"] = round(random.uniform(13.5, 17.8), 6)
        sale["longitud"] = round(random.uniform(-92.2, -88.1), 6)
        node = SubElement(root, "venta")
        for key, value in sale.items():
            SubElement(node, key).text = str(value)

    ElementTree(root).write(path, encoding="utf-8", xml_declaration=True)
    print(f"Fuente XML generada: {path} con {rows:,} registros")


def generate(rows: int) -> None:
    RAW_DIR.mkdir(parents=True, exist_ok=True)
    random.seed(710)

    csv_rows, json_rows, xml_rows = split_counts(rows)
    write_csv(1, csv_rows)
    write_json(csv_rows + 1, json_rows)
    write_xml(csv_rows + json_rows + 1, xml_rows)
    print(f"Dataset RetailX generado con {rows:,} registros en CSV, JSON y XML")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--rows", type=int, default=1_000_000)
    args = parser.parse_args()
    generate(args.rows)
