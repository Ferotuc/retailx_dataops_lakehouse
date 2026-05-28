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
