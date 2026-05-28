from pyspark.sql import Window
from pyspark.sql import functions as F

from jobs.spark_session import get_spark

SILVER_PATH = "delta/silver/sales_clean"
GOLD_BASE = "delta/gold"
OUTPUT_BASE = "output"


def save_gold(df, name: str) -> None:
    delta_path = f"{GOLD_BASE}/{name}"
    csv_path = f"{OUTPUT_BASE}/{name}"
    df.write.format("delta").mode("overwrite").option("overwriteSchema", "true").save(delta_path)
    df.coalesce(1).write.mode("overwrite").option("header", True).csv(csv_path)
    print(f"Gold creada: {delta_path} y CSV en {csv_path}")


def main() -> None:
    spark = get_spark("RetailX Gold")
    df = spark.read.format("delta").load(SILVER_PATH).cache()
    df.count()

    ventas_categoria = (
        df.groupBy("categoria")
        .agg(
            F.count("id_venta").alias("cantidad_ventas"),
            F.round(F.sum("total_venta"), 2).alias("total_vendido"),
            F.round(F.avg("total_venta"), 2).alias("ticket_promedio"),
        )
        .orderBy(F.desc("total_vendido"))
    )

    ventas_pais = (
        df.groupBy("pais")
        .agg(
            F.count("id_venta").alias("cantidad_ventas"),
            F.round(F.sum("total_venta"), 2).alias("total_vendido"),
        )
        .orderBy(F.desc("total_vendido"))
    )

    ventas_mes = (
        df.groupBy("anio", "mes")
        .agg(
            F.count("id_venta").alias("cantidad_ventas"),
            F.round(F.sum("total_venta"), 2).alias("total_vendido"),
            F.round(F.avg("total_venta"), 2).alias("ticket_promedio"),
        )
        .orderBy("anio", "mes")
    )

    ventas_fuente = (
        df.groupBy("fuente_origen", "formato_origen")
        .agg(
            F.count("id_venta").alias("cantidad_ventas"),
            F.round(F.sum("total_venta"), 2).alias("total_vendido"),
        )
        .orderBy(F.desc("total_vendido"))
    )

    top_productos = (
        df.groupBy("producto", "categoria")
        .agg(
            F.sum("cantidad").alias("unidades_vendidas"),
            F.round(F.sum("total_venta"), 2).alias("total_vendido"),
        )
        .orderBy(F.desc("total_vendido"))
        .limit(10)
    )

    kpis = df.agg(
        F.count("id_venta").alias("total_transacciones"),
        F.round(F.sum("total_venta"), 2).alias("ingresos_totales"),
        F.round(F.avg("total_venta"), 2).alias("ticket_promedio"),
        F.countDistinct("id_cliente").alias("clientes_unicos"),
        F.countDistinct("producto").alias("productos_unicos"),
        F.countDistinct("formato_origen").alias("formatos_ingestados"),
    )

    ventas_cliente = (
        df.groupBy("id_cliente")
        .agg(
            F.count("id_venta").alias("cantidad_ventas"),
            F.round(F.sum("total_venta"), 2).alias("total_comprado"),
            F.round(F.avg("total_venta"), 2).alias("promedio_venta"),
        )
        .orderBy(F.desc("total_comprado"))
    ).cache()
    ventas_cliente.count()

    top_10_ventas = (
        df.select(
            "id_venta",
            "fecha",
            "id_cliente",
            "producto",
            "categoria",
            "cantidad",
            "precio_unitario",
            "total_venta",
            "fuente_origen",
        )
        .orderBy(F.desc("total_venta"))
        .limit(10)
    )

    cliente_mayor_compra = ventas_cliente.limit(1)

    total_ingresos = df.agg(F.sum("total_venta").alias("total")).collect()[0]["total"]
    total_clientes = ventas_cliente.count()
    pareto_window = Window.orderBy(F.desc("total_comprado")).rowsBetween(Window.unboundedPreceding, 0)
    pareto_clientes = ventas_cliente.withColumn(
        "ingreso_acumulado", F.round(F.sum("total_comprado").over(pareto_window), 2)
    ).withColumn(
        "porcentaje_ingreso_acumulado",
        F.round((F.col("ingreso_acumulado") / F.lit(total_ingresos)) * 100, 4),
    ).withColumn(
        "rango_cliente",
        F.row_number().over(Window.orderBy(F.desc("total_comprado"))),
    ).cache()
    pareto_clientes.count()
    threshold_row = (
        pareto_clientes.filter(F.col("porcentaje_ingreso_acumulado") >= 80)
        .agg(F.min("rango_cliente").alias("rango"))
        .collect()[0]["rango"]
    )
    pareto_clientes_80 = pareto_clientes.filter(F.col("rango_cliente") <= F.lit(threshold_row)).cache()
    pareto_clientes_80.count()
    resumen_pareto_80 = pareto_clientes_80.agg(
        F.count("id_cliente").alias("clientes_para_80_pct_ingreso"),
        F.round((F.count("id_cliente") / F.lit(total_clientes)) * 100, 2).alias("porcentaje_clientes"),
        F.round(F.max("ingreso_acumulado"), 2).alias("ingreso_acumulado"),
        F.round(F.max("porcentaje_ingreso_acumulado"), 2).alias("porcentaje_ingreso"),
    )

    save_gold(ventas_categoria, "ventas_por_categoria")
    save_gold(ventas_pais, "ventas_por_pais")
    save_gold(ventas_mes, "ventas_por_mes")
    save_gold(ventas_fuente, "ventas_por_fuente")
    save_gold(top_productos, "top_productos")
    save_gold(kpis, "kpis_generales")
    save_gold(ventas_cliente, "ventas_por_cliente")
    save_gold(cliente_mayor_compra, "cliente_mayor_compra")
    save_gold(top_10_ventas, "top_10_ventas")
    save_gold(pareto_clientes_80, "pareto_clientes_detalle")
    save_gold(resumen_pareto_80, "pareto_clientes_80")

    print("Resumen de KPIs:")
    kpis.show(truncate=False)
    print("Cliente con mayor volumen de compra:")
    cliente_mayor_compra.show(truncate=False)
    print("Resumen Pareto 80%:")
    resumen_pareto_80.show(truncate=False)
    spark.stop()


if __name__ == "__main__":
    main()
