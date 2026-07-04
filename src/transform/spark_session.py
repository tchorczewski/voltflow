from pyspark.sql import SparkSession
import os

def get_spark(app_name: str='Voltflow', local:bool= False) -> SparkSession:
    '''
    Create and return a SparkSession

    Args:
        app_name (str): The name of the Spark application.
        local (bool): If True, run Spark in local mode. Default is False
    '''
    if local:
        builder = SparkSession.builder.master('local[*]').appName(app_name).config('spark.jars.packages', 'org.postgresql:postgresql:42.2.20')
    return builder.getOrCreate()



        