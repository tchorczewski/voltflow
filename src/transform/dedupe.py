from datetime import date
from typing import List

from pyspark.sql import DataFrame, SparkSession
from pyspark.sql import functions as F


def dedupe_data(spark: SparkSession) -> DataFrame:
    '''Deduplicate the latest day-ahead price file.'''
    df = spark.read.option("multiline", True).json(f'src/data/input/dayaheadprices_{date.today().strftime("%Y-%m-%d")}.json')
    df = df.dropDuplicates(['TimeUTC', 'PriceArea'])
    df = df.select(
        F.col('TimeUTC').alias('time_utc'),
        F.col('TimeDK').alias('time_dk'),
        F.col('PriceArea').alias('price_area'),
        F.col('DayAheadPriceDKK').alias('day_ahead_price_dkk'),
        F.col('DayAheadPriceEUR').alias('day_ahead_price_eur')
    )
    return df


def dedupe_multiple(spark: SparkSession, files: List[str]) -> List[DataFrame]:
    '''Deduplicate a list of input files.'''
    ans = []
    for file in files:
        df = spark.read.option("multiline", True).json(f'src/data/input/{file}')
        df = df.dropDuplicates(['TimeUTC', 'PriceArea'])
        df = df.select(
            F.col('TimeUTC').alias('time_utc'),
            F.col('TimeDK').alias('time_dk'),
            F.col('PriceArea').alias('price_area'),
            F.col('DayAheadPriceDKK').alias('day_ahead_price_dkk'),
            F.col('DayAheadPriceEUR').alias('day_ahead_price_eur')
        )
        ans.append(df)
    return ans