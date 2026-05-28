import argparse
import json
import os
import random
import time
from datetime import datetime, timezone

from kafka import KafkaProducer
from kafka.errors import NoBrokersAvailable

BOOTSTRAP_SERVERS = os.getenv("KAFKA_BOOTSTRAP_SERVERS", "kafka:9092")
TOPIC = os.getenv("KAFKA_TOPIC", "gpscamiones")
ROUTES = [
    ("GT-NORTE", (14.6349, -90.5069), (15.7835, -90.2308)),
    ("GT-SUR", (14.6349, -90.5069), (13.9126, -90.8093)),
    ("GT-OCC", (14.8347, -91.5181), (14.6349, -90.5069)),
    ("SV-ORIENTE", (13.6929, -89.2182), (13.4833, -88.1833)),
]


def connect_producer() -> KafkaProducer:
    while True:
        try:
            return KafkaProducer(
                bootstrap_servers=BOOTSTRAP_SERVERS,
                value_serializer=lambda value: json.dumps(value).encode("utf-8"),
                key_serializer=lambda value: value.encode("utf-8"),
                linger_ms=50,
            )
        except NoBrokersAvailable:
            print("Kafka no disponible aun, reintentando en 3 segundos...")
            time.sleep(3)


def make_event(event_id: int) -> dict:
    route, origin, destination = random.choice(ROUTES)
    truck_id = random.randint(1, 100)
    progress = random.random()
    lat = origin[0] + ((destination[0] - origin[0]) * progress) + random.uniform(-0.03, 0.03)
    lon = origin[1] + ((destination[1] - origin[1]) * progress) + random.uniform(-0.03, 0.03)
    speed = round(random.uniform(15, 95), 2)
    tons = round(random.uniform(5, 28), 2)
    delay_minutes = max(0, round(random.gauss(8, 12), 2))

    return {
        "event_id": event_id,
        "camion_id": truck_id,
        "ruta": route,
        "lat": round(lat, 6),
        "lon": round(lon, 6),
        "velocidad_kmh": speed,
        "toneladas": tons,
        "estado": "retrasado" if delay_minutes > 20 or speed < 25 else "normal",
        "retraso_min": delay_minutes,
        "event_time": datetime.now(timezone.utc).isoformat(),
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Productor GPS de camiones RetailX para Kafka")
    parser.add_argument("--events", type=int, default=0, help="Cantidad de eventos. 0 significa infinito.")
    parser.add_argument("--interval", type=float, default=2.0, help="Segundos entre eventos.")
    args = parser.parse_args()

    producer = connect_producer()
    print(f"Productor conectado a {BOOTSTRAP_SERVERS}, topic={TOPIC}")

    event_id = 1
    while args.events == 0 or event_id <= args.events:
        event = make_event(event_id)
        producer.send(TOPIC, key=str(event["camion_id"]), value=event)
        producer.flush()
        print("Evento enviado:", event)
        event_id += 1
        time.sleep(args.interval)


if __name__ == "__main__":
    main()
