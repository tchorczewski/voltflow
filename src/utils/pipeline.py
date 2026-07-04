import datetime
import os
from typing import Any

from src.ingest.client import fill_gaps, get_data
from src.transform.dedupe import dedupe_multiple
from src.utils.loader import write_to_db_multiple


def run_pipeline(spark: Any, conn: Any) -> None:
    '''Run the ingestion, deduplication, and loading pipeline.'''
    fill_gaps()
    get_data(datetime.date.today())
    dfs = dedupe_multiple(spark, os.listdir('src/data/input'))
    write_to_db_multiple(conn, dfs)