import os
import mysql.connector
from dotenv import load_dotenv

load_dotenv()
USER = os.getenv("user")
PASSWORD = os.getenv("password")

class MySQLConnection:
    def __init__(self):
        self.connection = mysql.connector.connect(
            host="localhost",
            user=USER,
            password=PASSWORD,
            database="classicmodels"
        )
        self.cursor = self.connection.cursor(dictionary=True)

    def execute(self,query, params=None):
        self.cursor.execute(query, params or ())
        return self.cursor.fetchall()

    def close(self):
        self.cursor.close()
        self.connection.close()