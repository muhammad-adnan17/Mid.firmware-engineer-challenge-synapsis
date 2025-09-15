"""
Database helper using mysql-connector-python.
Conventions follow assignment: snake_case variables, UPPER_CASE constants, camelCase functions, PascalCase class.
"""
import os
import mysql.connector
from mysql.connector import errorcode

DB_HOST = os.getenv("DB_HOST", "127.0.0.1")
DB_PORT = int(os.getenv("DB_PORT", "3306"))
DB_USER = os.getenv("DB_USER", "root")
DB_PASSWORD = os.getenv("DB_PASSWORD", "")
DB_NAME = os.getenv("DB_NAME", "ProjectDB")

class MySQLClient:
    def __init__(self):
        self.conn = None

    def connect(self):
        try:
            self.conn = mysql.connector.connect(
                host=DB_HOST,
                port=DB_PORT,
                user=DB_USER,
                password=DB_PASSWORD,
                database=DB_NAME,
                autocommit=True,
            )
        except mysql.connector.Error as err:
            if err.errno == errorcode.ER_BAD_DB_ERROR:
                raise RuntimeError("Database does not exist: %s" % DB_NAME) from err
            raise

    def getConnection(self):
        if self.conn is None or not self.conn.is_connected():
            self.connect()
        return self.conn

    def close(self):
        if self.conn and self.conn.is_connected():
            self.conn.close()
            self.conn = None
