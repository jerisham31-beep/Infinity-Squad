"""Database connection helper."""
import mysql.connector
from mysql.connector import Error
from config import Config


def get_db_connection():
    """Return a MySQL connection using app configuration."""
    return mysql.connector.connect(
        host=Config.DB_HOST,
        user=Config.DB_USER,
        password=Config.DB_PASSWORD,
        database=Config.DB_NAME,
    )


def execute_query(query, params=None, fetch_one=False, fetch_all=False, commit=False):
    """Execute a query with automatic connection handling."""
    conn = None
    cursor = None
    try:
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        cursor.execute(query, params or ())
        result = None
        if fetch_one:
            result = cursor.fetchone()
        elif fetch_all:
            result = cursor.fetchall()
        if commit:
            conn.commit()
            result = cursor.lastrowid if "INSERT" in query.upper() else result
        return result
    except Error as exc:
        if conn:
            conn.rollback()
        raise exc
    finally:
        if cursor:
            cursor.close()
        if conn:
            conn.close()
