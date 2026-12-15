import psycopg
import os
from dotenv import load_dotenv

load_dotenv()

def get_connection():
    db_host = os.getenv("DB_HOST")
    db_port = os.getenv("DB_PORT")
    db_name = os.getenv("DB_NAME")
    db_username = os.getenv("DB_USER")
    db_password = os.getenv("DB_PASSWORD")
    connection = psycopg.connect(host=db_host,port=db_port,dbname=db_name,user=db_username,password=db_password)
    return connection

if __name__ == "__main__":
    connection = get_connection()
    print("Database connection successful!")
    connection.close()