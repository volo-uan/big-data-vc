from pyspark.sql import SparkSession
from pyspark.sql import functions as F

spark = SparkSession.builder.appName("z3-boroughs").getOrCreate()

trips = spark.read.parquet("s3a://taxi/parquet/")

zones = (
    spark.read
    .option("header", True)
    .option("inferSchema", True)
    .csv("s3a://taxi/zones/taxi_zone_lookup.csv")
)

joined = trips.join(
    zones,
    trips.PULocationID == zones.LocationID,
    "inner"
)

boroughs = (
    joined.groupBy("Borough")
    .agg(
        F.count("*").alias("trips"),
        F.median("trip_distance").alias("median")
    )
    .orderBy(F.desc("trips"))
)

boroughs.explain()

for row in boroughs.collect():
    print(
        f"{row['Borough']}\t"
        f"{row['trips']}\t"
        f"{row['median']:.2f}"
    )

print()

top_zones = (
    joined.groupBy("Zone")
    .count()
    .orderBy(F.desc("count"))
    .limit(10)
)

for row in top_zones.collect():
    print(
        f"{row['Zone']}\t{row['count']}"
    )

spark.stop()