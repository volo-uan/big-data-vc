import sys

from pyspark.sql import SparkSession
from pyspark.sql import functions as F

mode = sys.argv[1]

spark = SparkSession.builder.appName("z2-schema").getOrCreate()

DDL = """
VendorID INT,
tpep_pickup_datetime TIMESTAMP,
tpep_dropoff_datetime TIMESTAMP,
passenger_count DOUBLE,
trip_distance DOUBLE,
RatecodeID DOUBLE,
store_and_fwd_flag STRING,
PULocationID INT,
DOLocationID INT,
payment_type INT,
fare_amount DOUBLE,
extra DOUBLE,
mta_tax DOUBLE,
tip_amount DOUBLE,
tolls_amount DOUBLE,
improvement_surcharge DOUBLE,
total_amount DOUBLE,
congestion_surcharge DOUBLE,
Airport_fee DOUBLE
"""

if mode == "infer":
    df = (
        spark.read
        .option("header", True)
        .option("inferSchema", True)
        .csv("s3a://taxi/csv/")
    )

elif mode == "ddl":
    df = (
        spark.read
        .option("header", True)
        .schema(DDL)
        .csv("s3a://taxi/csv/")
    )

else:
    raise ValueError("use infer or ddl")

result = (
    df.groupBy("PULocationID")
      .agg(
          F.avg("trip_distance").alias("mean_distance"),
          F.count("*").alias("trips")
      )
)

for row in result.collect():
    print(
        f"{row['PULocationID']}\t"
        f"{row['mean_distance']:.4f}\t"
        f"{row['trips']}"
    )

spark.stop()