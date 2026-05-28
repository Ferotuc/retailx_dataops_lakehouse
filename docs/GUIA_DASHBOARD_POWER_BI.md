# Guia de dashboard - Power BI sobre capa Gold

El proyecto genera tablas Gold en Delta Lake y exporta una copia CSV en `output/` para facilitar evidencias y conexion desde Power BI Desktop.

## Archivos recomendados para cargar

Desde Power BI usa **Obtener datos > Texto/CSV** y selecciona los archivos `part-*.csv` dentro de estas carpetas:

- `output/kpis_generales`
- `output/ventas_por_mes`
- `output/ventas_por_categoria`
- `output/ventas_por_pais`
- `output/ventas_por_fuente`
- `output/top_productos`
- `output/cliente_mayor_compra`
- `output/top_10_ventas`
- `output/pareto_clientes_80`

## Visuales sugeridos

- Tarjetas KPI: transacciones, ingresos totales, ticket promedio, clientes unicos.
- Grafico de columnas: ventas por mes.
- Grafico de barras: ventas por categoria.
- Mapa o barras: ventas por pais.
- Tabla: top 10 ventas individuales.
- Tabla: cliente con mayor compra total.
- Tarjeta o tabla: resumen Pareto 80%.

## Conexion directa a Delta

Si el entorno de Power BI tiene conector compatible con Delta Lake, conectar directamente a las rutas:

- `delta/gold/kpis_generales`
- `delta/gold/ventas_por_mes`
- `delta/gold/ventas_por_categoria`
- `delta/gold/ventas_por_pais`
- `delta/gold/ventas_por_fuente`
- `delta/gold/top_productos`
- `delta/gold/cliente_mayor_compra`
- `delta/gold/top_10_ventas`
- `delta/gold/pareto_clientes_80`

En una entrega local, la alternativa CSV en `output/` es suficiente para evidenciar el dashboard sobre la capa Gold.
