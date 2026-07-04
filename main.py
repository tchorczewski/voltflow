import os
from dotenv import load_dotenv

from src.db.connection import Connector
from src.reporting.reports import ReportRunner
from src.transform.spark_session import get_spark
from src.utils.pipeline import run_pipeline
from src.utils.writer import format_and_write


def main() -> None:
    """Run the pipeline and write the generated reports."""
    load_dotenv()
    spark = get_spark(local=True)
    conn = Connector(os.getenv("DB_HOST"), os.getenv("DB_DATABASE"), os.getenv("DB_USER"), os.getenv("DB_PASSWORD")).connect() # type: ignore
    report = ReportRunner(conn)
    run_pipeline(spark, conn)
    format_and_write(report.run_reports())
    conn.close()  # type: ignore
    spark.stop()


if __name__ == '__main__':
    main()