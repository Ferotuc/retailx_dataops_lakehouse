from jobs.spark_session import get_spark

TABLES = [
    "delta/gold/kpis_generales",
    "delta/gold/ventas_por_fuente",
    "delta/gold/ventas_por_categoria",
    "delta/gold/ventas_por_pais",
    "delta/gold/top_productos",
    "delta/gold/ventas_por_mes",
    "delta/gold/cliente_mayor_compra",
    "delta/gold/top_10_ventas",
    "delta/gold/pareto_clientes_80",
]


def main() -> None:
    spark = get_spark("RetailX Queries")
    for path in TABLES:
        print("\n" + "=" * 80)
        print(f"Consulta: {path}")
        spark.read.format("delta").load(path).show(20, truncate=False)
    spark.stop()


if __name__ == "__main__":
    main()
