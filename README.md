# RetailX Data Lakehouse con Delta Lake y Apache Spark

Proyecto academico basado en el caso **RetailX**. Implementa una arquitectura Lakehouse moderna con Apache Spark, Delta Lake y el patron Medallion: Bronze, Silver y Gold.

El pipeline genera un dataset de **1,000,000 de transacciones** dividido en fuentes heterogeneas:

- `CSV`: ERP + POS.
- `JSON`: Web + APIs.
- `XML`: IoT + GPS.

Tambien incluye un modulo de **Real-Time Analytics** con Apache Kafka y Spark Streaming en:

- `streaming_control_tower/`

## Objetivo

Construir un Lakehouse completo que permita:

- Diferenciar Data Warehouse, Data Lake y Lakehouse.
- Ingestar datos en una capa Bronze sin transformaciones de negocio.
- Limpiar, tipar, deduplicar y normalizar datos en Silver.
- Calcular KPIs, agregaciones y preguntas gerenciales en Gold.
- Exponer salidas CSV para evidencias y consumo desde Power BI.
- Simular una torre de control en tiempo real con Kafka, productor GPS y Spark Streaming.

## Diagramas

Para entender visualmente la solucion completa, revisar:

- `docs/DIAGRAMAS_ARQUITECTURA.md`

## Dashboard Visual

Para mostrar la solucion con graficos reales, abrir:

- `dashboard/index.html`

El dashboard usa datos generados desde la carpeta `output/` y presenta KPIs del Lakehouse, ventas por mes, ventas por fuente, Pareto y KPIs de la Torre de Control Real-Time.

## Estructura

```text
retailx_dataops_lakehouse/
├── Dockerfile
├── docker-compose.yml
├── requirements.txt
├── README.md
├── jobs/
│   ├── 01_generate_dataset.py
│   ├── 02_bronze.py
│   ├── 03_silver.py
│   ├── 04_gold.py
│   ├── 05_queries.py
│   ├── run_pipeline.py
│   └── spark_session.py
├── data/raw/   # fuentes CSV, JSON y XML generadas
├── delta/      # tablas Delta Lake Bronze, Silver y Gold
├── output/     # CSVs exportados para evidencias/dashboard
├── docs/       # informe, evidencias y guia de dashboard
└── streaming_control_tower/ # Kafka + Spark Streaming + KPIs en vivo
```

## Ejecucion

```powershell
docker compose build
docker compose up -d
docker compose exec -T retailx python jobs/run_pipeline.py --rows 1000000
```

Para una prueba rapida:

```powershell
docker compose exec -T retailx python jobs/run_pipeline.py --rows 10000
```

## Capas Medallion

### Bronze

Ingesta las fuentes originales como tablas Delta:

- `delta/bronze/erp_pos_sales`
- `delta/bronze/web_api_sales`
- `delta/bronze/iot_gps_sales`

### Silver

Unifica las fuentes y aplica reglas de calidad:

- Eliminacion de duplicados por `id_venta`.
- Conversion de tipos numericos y fechas.
- Normalizacion de texto.
- Calculo de `total_venta`, `anio` y `mes`.

Salida:

- `delta/silver/sales_clean`

### Gold

Genera tablas analiticas:

- `delta/gold/kpis_generales`
- `delta/gold/ventas_por_categoria`
- `delta/gold/ventas_por_pais`
- `delta/gold/ventas_por_mes`
- `delta/gold/ventas_por_fuente`
- `delta/gold/top_productos`
- `delta/gold/ventas_por_cliente`

Responde las preguntas gerenciales:

- `delta/gold/cliente_mayor_compra`
- `delta/gold/top_10_ventas`
- `delta/gold/pareto_clientes_80`
- `delta/gold/pareto_clientes_detalle`

Cada tabla Gold tambien se exporta a `output/` como CSV.

## Preguntas de analisis incluidas

1. Que cliente acumula el mayor volumen de compra total.
2. Cuales son las 10 ventas de mayor importe individual.
3. Cual es el monto promedio de venta por cliente.
4. Que rango de clientes concentra el 80% del ingreso usando Pareto.

## Evidencias recomendadas

- Captura de `docker compose build`.
- Captura de `docker compose up -d`.
- Captura de `docker compose ps`.
- Captura de la ejecucion final con `--rows 1000000`.
- Carpetas `data/raw`, `delta/` y `output/`.
- Resultados de `kpis_generales`, `cliente_mayor_compra`, `top_10_ventas` y `pareto_clientes_80`.

## Modulo Real-Time

Para ejecutar la parte de streaming:

```powershell
cd "C:\Users\USUARIO\Documents\fernando\retailx_dataops_lakehouse\streaming_control_tower"
docker compose build
docker compose up -d
docker compose exec -T kafka kafka-topics --create --if-not-exists --topic gpscamiones --bootstrap-server localhost:9092 --partitions 3 --replication-factor 1
docker compose exec -T streaming python producer_gps.py --events 20 --interval 1
docker compose exec -T streaming python streaming_kpis.py --duration 90
```

Mas detalles en `streaming_control_tower/README.md`.
