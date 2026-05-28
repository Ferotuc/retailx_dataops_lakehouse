# Dashboard visual RetailX

Dashboard HTML local para mostrar la tarea de forma grafica:

- KPIs generales del Lakehouse.
- Ventas mensuales.
- Ventas por fuente CSV, JSON y XML.
- Ventas por categoria.
- Pareto de clientes.
- KPIs de la Torre de Control Real-Time.
- Top 10 ventas individuales.

## Abrir

Abre este archivo en el navegador:

```text
dashboard/index.html
```

Tambien puedes abrirlo con doble clic desde el explorador de archivos.

## Actualizar datos

Despues de volver a ejecutar el pipeline batch, regenera el archivo `data.js` con:

```powershell
cd "C:\Users\USUARIO\Documents\fernando\retailx_dataops_lakehouse"
python dashboard\generate_dashboard_data.py
```

Si `python` no esta en el PATH, usa el Python incluido en Codex o abre el dashboard con los datos ya generados.
