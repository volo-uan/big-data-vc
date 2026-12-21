import sys

from pyspark.sql import SparkSession
from pyspark.sql import functions as F

mode = sys.argv[1]

spark = SparkSession.builder.appName("z4-partitions").getOrCreate()

if mode == "write":
    df = (
        spark.read.parquet("s3a://taxi/parquet/")
        .withColumn("year", F.year("tpep_pickup_datetime"))
        .withColumn("month", F.month("tpep_pickup_datetime"))
    )

    (
        df.write
        .mode("overwrite")
        .partitionBy("year", "month")
        .parquet("s3a://taxi/by-month/")
    )

elif mode == "raw":
    df = spark.read.parquet("s3a://taxi/parquet/")

    result = (
        df.filter(
            (F.year("tpep_pickup_datetime") == 2024)
            & (F.month("tpep_pickup_datetime") == 3)
        )
        .agg(
            F.count("*").alias("trips"),
            F.avg("trip_distance").alias("mean")
        )
    )

    result.explain()

    row = result.first()
    print(f"trips: {row['trips']}")
    print(f"mean: {row['mean']:.4f}")

elif mode == "split":
    df = spark.read.parquet("s3a://taxi/by-month/")

    result = (
        df.filter(
            (F.col("year") == 2024)
            & (F.col("month") == 3)
        )
        .agg(
            F.count("*").alias("trips"),
            F.avg("trip_distance").alias("mean")
        )
    )

    result.explain()

    row = result.first()
    print(f"trips: {row['trips']}")
    print(f"mean: {row['mean']:.4f}")

else:
    raise ValueError("use write, raw or split")

spark.stop()