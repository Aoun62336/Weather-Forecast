# db.py
import mysql.connector # type: ignore
import bcrypt  # for password hashing
from config import DATABASE_CONFIG

def get_db_connection():
    """Establish a database connection."""
    return mysql.connector.connect(
        host=DATABASE_CONFIG['host'],
        user=DATABASE_CONFIG['user'],
        password=DATABASE_CONFIG['password'],
        database=DATABASE_CONFIG['database']
    )

def register_user(username, email, password):
    """Register a new user."""
    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        # Hash the password
        password_hash = bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt())
        cursor.execute(
            "INSERT INTO users (username, email, password_hash) VALUES (%s, %s, %s)",
            (username, email, password_hash)
        )
        conn.commit()
    except mysql.connector.Error as err:
        print(f"Error: {err}")
    finally:
        cursor.close()
        conn.close()

def authenticate_user(email, password):
    """Authenticate a user by email and password."""
    conn = get_db_connection()
    cursor = conn.cursor()
    user = None
    try:
        cursor.execute("SELECT id, username, password_hash FROM users WHERE email = %s", (email,))
        result = cursor.fetchone()
        if result and bcrypt.checkpw(password.encode('utf-8'), result[2].encode('utf-8')):
            user = {"id": result[0], "username": result[1]}
    except mysql.connector.Error as err:
        print(f"Error: {err}")
    finally:
        cursor.close()
        conn.close()
    return user

def add_favorite_city(user_id, city):
    """Add a new city to the user's favorites if not already in the database."""
    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        cursor.execute(
            "INSERT IGNORE INTO favorite_cities (city, user_id) VALUES (%s, %s)",
            (city, user_id)
        )
        conn.commit()
    except mysql.connector.Error as err:
        print(f"Error: {err}")
    finally:
        cursor.close()
        conn.close()


def get_favorite_cities(user_id):
    """Retrieve all favorite cities for a specific user."""
    conn = get_db_connection()
    cursor = conn.cursor()
    cities = []
    try:
        cursor.execute(
            "SELECT city FROM favorite_cities WHERE user_id = %s",
            (user_id,)
        )
        cities = [row[0] for row in cursor.fetchall()]
    except mysql.connector.Error as err:
        print(f"Error: {err}")
    finally:
        cursor.close()
        conn.close()
    return cities

def remove_favorite_city(user_id, city):
    """Remove a city from the user's favorites."""
    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        cursor.execute(
            "DELETE FROM favorite_cities WHERE city = %s AND user_id = %s",
            (city, user_id)
        )
        conn.commit()
    except mysql.connector.Error as err:
        print(f"Error: {err}")
    finally:
        cursor.close()
        conn.close()
