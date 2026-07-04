from typing import Any, Optional

import psycopg2


class Connector:
    def __init__(self, host: str, dbname: str, user: str, password: str) -> None:
        '''Store database connection settings.'''
        self.host = host
        self.dbname = dbname
        self.user = user
        self.password = password

    def connect(self) -> Optional[Any]:
        '''Open a PostgreSQL connection if credentials are valid.'''
        try:
            conn = psycopg2.connect(
                host=self.host,
                dbname=self.dbname,
                user=self.user,
                password=self.password
            )
            return conn
        except psycopg2.Error as e:
            print(f'Database connection error: {e}')
            return None