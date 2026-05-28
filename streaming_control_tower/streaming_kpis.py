import argparse
import os

from pyspark.sql import SparkSession
from pyspark.sql import functions as F
from pyspark.sql.types import (
    DoubleType,
    IntegerType,
    StringType,
    StructField,
    StructType,
    TimestampType,
)

BOOTSTRAP_SERVERS = os.getenv("KAFKA_BOOTSTRAP_SERVERS", "kafka:9092")
TOPIC = os.getenv("KAFKA_TOPIC", "gpscamiones")
KAFKA_PACKAGE = "org.apache.spark:spark-sql-kafka-0-10_2.12:3.5.1"


def get_spark() -> SparkSession:
    return (
        SparkSession.builder.appName("RetailX Real-Time Control Tower")
        .master("local[*]")
        .config("spark.sql.shuffle.partitions", "4")
        .config("spark.jars.packages", KAFKA_PACKAGE)
        .getOrCreate()
    )


def parse_events(spark: SparkSession):
    schema = StructType(
        [
            StructField("event_id", IntegerType()),
            StructField("camion_id", IntegerType()),
            StructField("ruta", StringType()),
            StructField("lat", DoubleType()),
            StructField("lon", DoubleType()),
            StructField("velocidad_kmh", DoubleType()),
            StructField("toneladas", DoubleType()),
            StructField("estado", StringType()),
            StructField("retraso_min", DoubleType()),
            StructField("event_time", StringType()),
        ]
    )

    stream = (
        spark.readStream.format("kafka")
        .option("kafka.bootstrap.servers", BOOTSTRAP_SERVERS)
        .option("subscribe", TOPIC)
        .option("startingOffsets", "earliest")
        .load()
    )

    return (
        stream.select(F.from_json(F.col("value").cast("string"), schema).alias("event"))
        .select("event.*")
        .withColumn("event_time_ts", F.col("event_time").cast(TimestampType()))
        .filter(F.col("event_time_ts").isNotNull())
    )


def build_kpis(events):
    active_window = F.window("event_time_ts", "30 seconds", "10 seconds")

    return (
        events.withWatermark("event_time_ts", "10 seconds")
        .groupBy(active_window.alias("ventana"), "ruta")
        .agg(
            F.approx_count_distinct("camion_id").alias("camiones_activos"),
            F.round(F.sum("toneladas"), 2).alias("toneladas_transportadas"),
            F.round(F.avg("velocidad_kmh"), 2).alias("velocidad_promedio"),
            F.round(F.avg("retraso_min"), 2).alias("tiempo_espera_promedio_min"),
            F.sum(F.when(F.col("estado") == "retrasado", 1).otherwise(0)).alias("alertas_retraso"),
            F.round(
                (
                    F.sum(F.when(F.col("estado") == "normal", 1).otherwise(0))
                    / F.count("*")
                )
                * 100,
                2,
            ).alias("eficiencia_flota_pct"),
        )
        .select(
            F.col("ventana.start").alias("inicio_ventana"),
            F.col("ventana.end").alias("fin_ventana"),
            "ruta",
            "camiones_activos",
            "toneladas_transportadas",
            "velocidad_promedio",
            "tiempo_espera_promedio_min",
            "alertas_retraso",
            "eficiencia_flota_pct",
        )
    )


def main() -> None:
    parser = argparse.ArgumentParser(description="Consumidor Spark Streaming para KPIs en vivo")
    parser.add_argument("--duration", type=int, default=0, help="Segundos a ejecutar. 0 significa continuo.")
    args = parser.parse_args()

    spark = get_spark()
    spark.sparkContext.setLogLevel("WARN")
    events = parse_events(spark)
    kpis = build_kpis(events)

    query_console = (
        kpis.writeStream.outputMode("update")
        .format("console")
        .option("truncate", False)
        .option("numRows", 50)
        .trigger(processingTime="10 seconds")
        .start()
    )

    query_files = (
        kpis.writeStream.outputMode("append")
        .format("parquet")
        .option("path", "output/streaming_kpis")
        .option("checkpointLocation", "checkpoint/streaming_kpis")
        .trigger(processingTime="10 seconds")
        .start()
    )

    print(f"Consumidor Spark Streaming escuchando {TOPIC} en {BOOTSTRAP_SERVERS}")
    if args.duration > 0:
        query_console.awaitTermination(args.duration)
        query_files.stop()
        query_console.stop()
    else:
        query_console.awaitTermination()


if __name__ == "__main__":
    main()
