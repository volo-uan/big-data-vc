import sys

from pyspark.sql import SparkSession
from pyspark.sql import functions as F

mode = sys.argv[1]

spark = SparkSession.builder.appName("z1-hours").getOrCreate()

if mode == "jan":
    trips = spark.read.parquet(
        "s3a://taxi/parquet/yellow_tripdata_2024-01.parquet"
    )
elif mode == "year":
    trips = spark.read.parquet(
        "s3a://taxi/parquet/"
    )
else:
    raise ValueError("use jan or year")

hours = (
    trips.withColumn(
        "hour",
        F.hour("tpep_pickup_datetime")
    )
    .withColumn(
        "trip_minutes",
        (
            F.unix_timestamp("tpep_dropoff_datetime")
            - F.unix_timestamp("tpep_pickup_datetime")
        ) / 60.0
    )
)

result = (
    hours.groupBy("hour")
    .agg(
        F.count("*").alias("trips"),
        F.median("trip_minutes").alias("minutes"),
        F.median("trip_distance").alias("miles"),
    )
    .orderBy("hour")
)

for row in result.collect():
    print(
        f"{row['hour']}\t"
        f"{row['trips']}\t"
        f"{row['minutes']:.2f}\t"
        f"{row['miles']:.2f}"
    )

spark.stop()
