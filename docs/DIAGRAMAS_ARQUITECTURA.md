# Diagramas de arquitectura - RetailX

Este documento resume graficamente como se conectan las dos partes de la tarea:

- Data Lakehouse con Spark y Delta Lake.
- Real-Time Analytics con Kafka y Spark Streaming.

## Vista general

```mermaid
flowchart LR
    A["Tarea 07<br/>Data-Lakehouse y Real-Time"] --> B["Parte 1<br/>Data Lakehouse"]
    A --> C["Parte 2<br/>Real-Time Analytics"]

    B --> B1["Fuentes CSV, JSON, XML"]
    B1 --> B2["Spark Batch"]
    B2 --> B3["Delta Lake<br/>Bronze, Silver, Gold"]
    B3 --> B4["KPIs gerenciales<br/>Power BI / CSV"]

    C --> C1["Camiones GPS"]
    C1 --> C2["Productor Python"]
    C2 --> C3["Kafka<br/>topic gpscamiones"]
    C3 --> C4["Spark Streaming"]
    C4 --> C5["KPIs en vivo<br/>Torre de Control"]
```

## Lakehouse: arquitectura Medallion

```mermaid
flowchart TD
    S1["ERP + POS<br/>CSV"] --> BR1["Bronze<br/>erp_pos_sales"]
    S2["Web + APIs<br/>JSON"] --> BR2["Bronze<br/>web_api_sales"]
    S3["IoT + GPS<br/>XML"] --> BR3["Bronze<br/>iot_gps_sales"]

    BR1 --> SIL["Silver<br/>sales_clean"]
    BR2 --> SIL
    BR3 --> SIL

    SIL --> G1["Gold<br/>kpis_generales"]
    SIL --> G2["Gold<br/>ventas_por_mes"]
    SIL --> G3["Gold<br/>ventas_por_fuente"]
    SIL --> G4["Gold<br/>cliente_mayor_compra"]
    SIL --> G5["Gold<br/>top_10_ventas"]
    SIL --> G6["Gold<br/>pareto_clientes_80"]

    G1 --> OUT["output/<br/>CSVs para evidencias y Power BI"]
    G2 --> OUT
    G3 --> OUT
    G4 --> OUT
    G5 --> OUT
    G6 --> OUT
```

## Flujo Batch

```mermaid
sequenceDiagram
    participant U as Usuario
    participant D as Docker
    participant P as Pipeline Spark
    participant DL as Delta Lake
    participant O as Output CSV

    U->>D: docker compose up -d
    U->>P: python jobs/run_pipeline.py --rows 1000000
    P->>P: Genera CSV, JSON y XML
    P->>DL: Escribe Bronze
    P->>DL: Limpia y escribe Silver
    P->>DL: Calcula Gold
    P->>O: Exporta resultados CSV
    P-->>U: Pipeline finalizado correctamente
```

## Real-Time: Kafka + Spark Streaming

```mermaid
flowchart LR
    GPS["Camiones GPS<br/>eventos cada segundo"] --> PROD["producer_gps.py<br/>Productor Python"]
    PROD --> TOPIC["Kafka Topic<br/>gpscamiones"]
    TOPIC --> SPARK["streaming_kpis.py<br/>Spark Structured Streaming"]

    SPARK --> KPI1["Camiones activos"]
    SPARK --> KPI2["Toneladas transportadas"]
    SPARK --> KPI3["Velocidad promedio"]
    SPARK --> KPI4["Alertas de retraso"]
    SPARK --> KPI5["Eficiencia de flota"]

    KPI1 --> DASH["Torre de Control<br/>Dashboard ejecutivo"]
    KPI2 --> DASH
    KPI3 --> DASH
    KPI4 --> DASH
    KPI5 --> DASH
```

## Flujo Real-Time

```mermaid
sequenceDiagram
    participant U as Usuario
    participant Z as Zookeeper
    participant K as Kafka
    participant P as Productor GPS
    participant S as Spark Streaming

    U->>Z: docker compose up -d
    U->>K: Crear topic gpscamiones
    U->>S: Ejecutar consumidor streaming_kpis.py
    U->>P: Ejecutar producer_gps.py
    P->>K: Envia eventos GPS JSON
    K->>S: Entrega eventos del topic
    S->>S: Calcula KPIs por ventana
    S-->>U: Muestra tabla de KPIs en consola
```

## Que evidencia cada parte

| Parte | Que demuestra | Evidencia |
| --- | --- | --- |
| Docker | Entorno reproducible | Contenedores activos en Docker Desktop |
| Bronze | Ingesta sin transformacion | Tablas Delta por fuente |
| Silver | Limpieza y normalizacion | `sales_clean` con 1M registros |
| Gold | Analitica de negocio | KPIs, Pareto, top ventas |
| Kafka | Mensajeria distribuida | Topic `gpscamiones` creado |
| Productor | Simulacion de eventos | Eventos GPS impresos en consola |
| Spark Streaming | Procesamiento en vivo | Tabla de KPIs por ventana |

## Como explicarlo en palabras simples

La primera parte procesa datos historicos en lote: genera ventas, las limpia y calcula indicadores gerenciales. La segunda parte simula datos que llegan en vivo desde camiones GPS: Kafka recibe los eventos y Spark Streaming calcula KPIs operacionales por ventanas de tiempo.

Juntas forman una **Torre de Control Inteligente**: el Lakehouse conserva el historico confiable y el modulo Real-Time permite monitorear lo que esta pasando ahora.
