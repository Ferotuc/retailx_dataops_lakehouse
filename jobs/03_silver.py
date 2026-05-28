from functools import reduce

from pyspark.sql import functions as F

from jobs.spark_session import get_spark

BRONZE_TABLES = [
    "delta/bronze/erp_pos_sales",
    "delta/bronze/web_api_sales",
    "delta/bronze/iot_gps_sales",
]
SILVER_PATH = "delta/silver/sales_clean"
BUSINESS_COLUMNS = [
    "id_venta",
    "fecha",
    "id_cliente",
    "pais",
    "sucursal",
    "producto",
    "categoria",
    "cantidad",
    "precio_unitario",
    "canal",
    "metodo_pago",
    "fuente_origen",
    "formato_origen",
    "fecha_ingesta",
]


def normalize_for_union(df):
    for column in BUSINESS_COLUMNS:
        if column not in df.columns:
            df = df.withColumn(column, F.lit(None))
    return df.select([F.col(column).cast("string").alias(column) for column in BUSINESS_COLUMNS])


def main() -> None:
    spark = get_spark("RetailX Silver")
    bronze_frames = [normalize_for_union(spark.read.format("delta").load(path)) for path in BRONZE_TABLES]
    df = reduce(lambda left, right: left.unionByName(right), bronze_frames)

    clean = (
        df.dropDuplicates(["id_venta"])
        .withColumn("id_venta", F.col("id_venta").cast("long"))
        .withColumn("fecha", F.to_date("fecha"))
        .withColumn("id_cliente", F.col("id_cliente").cast("long"))
        .withColumn("pais", F.initcap(F.trim(F.col("pais"))))
        .withColumn("sucursal", F.trim(F.col("sucursal")))
        .withColumn("producto", F.trim(F.col("producto")))
        .withColumn("categoria", F.initcap(F.trim(F.col("categoria"))))
        .withColumn("cantidad", F.col("cantidad").cast("int"))
        .withColumn("precio_unitario", F.col("precio_unitario").cast("double"))
        .withColumn("total_venta", F.round(F.col("cantidad") * F.col("precio_unitario"), 2))
        .withColumn("anio", F.year("fecha"))
        .withColumn("mes", F.month("fecha"))
        .filter(F.col("id_venta").isNotNull())
        .filter(F.col("fecha").isNotNull())
        .filter(F.col("id_cliente").isNotNull())
        .filter(F.col("cantidad") > 0)
        .filter(F.col("precio_unitario") > 0)
    )

    clean.write.format("delta").mode("overwrite").option("overwriteSchema", "true").save(SILVER_PATH)
    print("Capa Silver creada en:", SILVER_PATH)
    print("Registros Silver:", clean.count())
    spark.stop()


if __name__ == "__main__":
    main()
