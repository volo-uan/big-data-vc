"""List 6, Z0: the first program on the cluster without Hadoop - count the January trips stored in MinIO."""
from pyspark.sql import SparkSession

spark = SparkSession.builder.appName("z0-count").getOrCreate()
df = spark.read.parquet("s3a://taxi/parquet/yellow_tripdata_2024-01.parquet")
print("rows:", df.count(), " partitions:", df.rdd.getNumPartitions())
spark.stop()
