from pathlib import Path
from xml.etree import ElementTree

from pyspark.sql import functions as F

from jobs.spark_session import get_spark

RAW_DIR = Path("data/raw")
BRONZE_BASE = "delta/bronze"


def add_lineage(df, source: str, fmt: str):
    return (
        df.withColumn("fuente_origen", F.lit(source))
        .withColumn("formato_origen", F.lit(fmt))
        .withColumn("fecha_ingesta", F.current_timestamp())
    )


def load_xml_sales(spark):
    path = RAW_DIR / "iot_gps_sales.xml"
    root = ElementTree.parse(path).getroot()
    rows = []
    for node in root.findall("venta"):
        rows.append({child.tag: child.text for child in list(node)})
    return spark.createDataFrame(rows)


def save_bronze(df, name: str) -> int:
    path = f"{BRONZE_BASE}/{name}"
    df.write.format("delta").mode("overwrite").option("overwriteSchema", "true").save(path)
    count = df.count()
    print(f"Capa Bronze creada en: {path}")
    print(f"Registros Bronze {name}: {count}")
    return count


def main() -> None:
    spark = get_spark("RetailX Bronze")

    csv_df = (
        spark.read.option("header", True)
        .option("inferSchema", True)
        .csv(str(RAW_DIR / "erp_pos_sales.csv"))
    )
    json_df = spark.read.json(str(RAW_DIR / "web_api_sales.json"))
    xml_df = load_xml_sales(spark)

    total = 0
    total += save_bronze(add_lineage(csv_df, "ERP + POS", "CSV"), "erp_pos_sales")
    total += save_bronze(add_lineage(json_df, "Web + APIs", "JSON"), "web_api_sales")
    total += save_bronze(add_lineage(xml_df, "IoT + GPS", "XML"), "iot_gps_sales")

    print(f"Registros Bronze totales: {total}")
    spark.stop()


if __name__ == "__main__":
    main()
