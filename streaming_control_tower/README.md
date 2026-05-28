# RetailX Real-Time Control Tower

Modulo de tiempo real para la tarea **Data-Lakehouse y Real-Time**. Implementa una Torre de Control Inteligente con Apache Kafka, productor Python y Spark Structured Streaming.

## Arquitectura

```text
Camiones GPS -> Productor Python -> Kafka topic gpscamiones -> Spark Streaming -> KPIs en vivo -> output/streaming_kpis
```

## Componentes

- `zookeeper`: coordinador del cluster Kafka.
- `kafka`: broker de mensajeria distribuida.
- `streaming`: contenedor Python + Spark para ejecutar productor y consumidor.
- `producer_gps.py`: simula eventos GPS de camiones cada N segundos.
- `streaming_kpis.py`: consume el topic Kafka y calcula KPIs en ventanas de tiempo.

## Ejecutar

Desde esta carpeta:

```powershell
cd "C:\Users\USUARIO\Documents\fernando\retailx_dataops_lakehouse\streaming_control_tower"
docker compose build
docker compose up -d
```

Crear el topico:

```powershell
docker compose exec -T kafka kafka-topics --create --if-not-exists --topic gpscamiones --bootstrap-server localhost:9092 --partitions 3 --replication-factor 1
```

Verificar el topico:

```powershell
docker compose exec -T kafka kafka-topics --list --bootstrap-server localhost:9092
```

Generar eventos de prueba:

```powershell
docker compose exec -T streaming python producer_gps.py --events 20 --interval 1
```

Ejecutar consumidor Spark Streaming durante 90 segundos:

```powershell
docker compose exec -T streaming python streaming_kpis.py --duration 90
```

Para una demostracion continua, abre dos PowerShell:

Terminal 1:

```powershell
docker compose exec -T streaming python streaming_kpis.py
```

Terminal 2:

```powershell
docker compose exec -T streaming python producer_gps.py --interval 2
```

## KPIs calculados

Spark Streaming calcula KPIs por ruta y ventana de 30 segundos:

- Camiones activos.
- Toneladas transportadas.
- Velocidad promedio.
- Tiempo de espera promedio.
- Alertas de retraso.
- Eficiencia de flota.

Los resultados se muestran en consola y tambien se escriben en:

```text
output/streaming_kpis
checkpoint/streaming_kpis
```

## Evidencias recomendadas

- Docker Desktop con `retailx_zookeeper`, `retailx_kafka` y `retailx_streaming_spark` activos.
- Comando de creacion/listado del topic `gpscamiones`.
- Consola del productor enviando eventos GPS.
- Consola de Spark Streaming mostrando KPIs por ventana.
- Carpeta `output/streaming_kpis` creada.
