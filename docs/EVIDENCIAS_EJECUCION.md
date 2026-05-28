# Evidencias de ejecucion - RetailX Data Lakehouse

Fecha de ejecucion: 2026-05-28

## Carpeta de trabajo

`C:\Users\USUARIO\Documents\fernando\retailx_dataops_lakehouse`

## Comandos ejecutados

```powershell
docker compose build
docker compose up -d
docker compose ps
docker compose exec -T retailx python jobs/run_pipeline.py --rows 1000000
```

## Fuentes generadas

- `data/raw/erp_pos_sales.csv`: 600,000 registros.
- `data/raw/web_api_sales.json`: 250,000 registros.
- `data/raw/iot_gps_sales.xml`: 150,000 registros.
- Total: 1,000,000 registros.

## Resultado de capas

- Bronze ERP + POS: 600,000 registros.
- Bronze Web + APIs: 250,000 registros.
- Bronze IoT + GPS: 150,000 registros.
- Bronze total: 1,000,000 registros.
- Silver: 1,000,000 registros.
- Gold: tablas analiticas y CSVs generados correctamente.

## KPIs finales

| total_transacciones | ingresos_totales | ticket_promedio | clientes_unicos | productos_unicos | formatos_ingestados |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 1,000,000 | 7,016,841,740.59 | 7,016.84 | 119,975 | 10 | 3 |

## Preguntas gerenciales

### Cliente con mayor compra total

| id_cliente | cantidad_ventas | total_comprado | promedio_venta |
| ---: | ---: | ---: | ---: |
| 103397 | 13 | 365,697.66 | 28,130.59 |

### Pareto 80%

| clientes_para_80_pct_ingreso | porcentaje_clientes | ingreso_acumulado | porcentaje_ingreso |
| ---: | ---: | ---: | ---: |
| 63,022 | 52.53 | 5,613,509,790.35 | 80.00 |

### Top 10 ventas

La tabla completa fue generada en:

- `delta/gold/top_10_ventas`
- `output/top_10_ventas`

## Salidas Gold generadas

- `delta/gold/kpis_generales`
- `delta/gold/ventas_por_categoria`
- `delta/gold/ventas_por_pais`
- `delta/gold/ventas_por_mes`
- `delta/gold/ventas_por_fuente`
- `delta/gold/top_productos`
- `delta/gold/ventas_por_cliente`
- `delta/gold/cliente_mayor_compra`
- `delta/gold/top_10_ventas`
- `delta/gold/pareto_clientes_80`
- `delta/gold/pareto_clientes_detalle`

Cada tabla tambien tiene una copia CSV en `output/`.

## Evidencias Real-Time

Modulo creado en:

- `streaming_control_tower/`

Componentes implementados:

- Docker Compose con Zookeeper, Kafka y Spark/Python.
- Topico Kafka: `gpscamiones`.
- Productor Python: `producer_gps.py`.
- Consumidor Spark Streaming: `streaming_kpis.py`.

KPIs calculados en tiempo real:

- Camiones activos.
- Toneladas transportadas.
- Velocidad promedio.
- Tiempo de espera promedio.
- Alertas de retraso.
- Eficiencia de flota.

Comandos principales:

```powershell
cd "C:\Users\USUARIO\Documents\fernando\retailx_dataops_lakehouse\streaming_control_tower"
docker compose build
docker compose up -d
docker compose exec -T kafka kafka-topics --create --if-not-exists --topic gpscamiones --bootstrap-server localhost:9092 --partitions 3 --replication-factor 1
docker compose exec -T streaming python producer_gps.py --events 20 --interval 1
docker compose exec -T streaming python streaming_kpis.py --duration 90
```

Prueba realizada:

- Stack Real-Time levantado correctamente con `retailx_zookeeper`, `retailx_kafka` y `retailx_streaming_spark`.
- Topico `gpscamiones` creado correctamente.
- Productor envio 25 eventos GPS de prueba.
- Spark Streaming calculo KPIs por ventana y ruta.
- Se genero salida en `streaming_control_tower/output/streaming_kpis`.

Ejemplo de KPIs observados:

| ruta | camiones_activos | toneladas_transportadas | velocidad_promedio | alertas_retraso | eficiencia_flota_pct |
| --- | ---: | ---: | ---: | ---: | ---: |
| GT-SUR | 9 | 161.54 | 67.60 | 1 | 88.89 |
| GT-OCC | 6 | 97.55 | 38.24 | 4 | 33.33 |
| GT-NORTE | 4 | 66.18 | 59.61 | 1 | 75.00 |
