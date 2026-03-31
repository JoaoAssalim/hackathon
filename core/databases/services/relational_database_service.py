import os
import logging
import psycopg2

from dotenv import load_dotenv

logger = logging.getLogger(__name__)

load_dotenv()

class RelationalDatabaseHandler:
    def __init__(self):
        self.cursor = self._build_database_connection()


    def _build_database_connection(self):
        pg_connection_dict = {
            'dbname': os.getenv("EXTERNAL_DB_NAME"),
            'user': os.getenv("EXTERNAL_DB_USER"),
            'password': os.getenv("EXTERNAL_DB_PASSWORD"),
            'port': os.getenv("EXTERNAL_DB_PORT"),
            'host': os.getenv("EXTERNAL_DB_HOST")
        }

        connection = psycopg2.connect(**pg_connection_dict)
        return connection.cursor()


    def get_database_information(self, table, user_id):
        self.cursor.execute(f"SELECT * from {table} where user_id={user_id};")
        data = self.cursor.fetchall()
        logger.info("Database query result | table=%s | user_id=%s | rows=%s", table, user_id, data)
        return data

