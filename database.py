import sqlite3
import bcrypt

DB_NAME = "yams.db"

def init_db():
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    # Users Table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password_hash BLOB NOT NULL,
            is_admin BOOLEAN NOT NULL DEFAULT 0
        )
    ''')

    # Libraries Table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS libraries (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            path TEXT NOT NULL,
            type TEXT NOT NULL  -- 'movies', 'tv', 'music', 'other'
        )
    ''')

    conn.commit()
    conn.close()

# --- Users ---

def user_exists():
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute('SELECT count(*) FROM users')
    count = cursor.fetchone()[0]
    conn.close()
    return count > 0

def get_all_users():
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute('SELECT id, username, is_admin FROM users')
    users = cursor.fetchall()
    conn.close()
    return users

def get_user(user_id):
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute('SELECT id, username, is_admin FROM users WHERE id = ?', (user_id,))
    user = cursor.fetchone()
    conn.close()
    return user

def create_user(username, password, is_admin=False):
    salt = bcrypt.gensalt()
    hashed = bcrypt.hashpw(password.encode('utf-8'), salt)

    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    cursor.execute('SELECT count(*) FROM users')
    count = cursor.fetchone()[0]
    if count == 0:
        is_admin = True

    try:
        cursor.execute('INSERT INTO users (username, password_hash, is_admin) VALUES (?, ?, ?)',
                       (username, hashed, is_admin))
        conn.commit()
        success = True
    except sqlite3.IntegrityError:
        success = False
    finally:
        conn.close()

    return success

def update_user(user_id, username=None, password=None, is_admin=None):
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    try:
        if username:
            cursor.execute('UPDATE users SET username = ? WHERE id = ?', (username, user_id))

        if password:
            salt = bcrypt.gensalt()
            hashed = bcrypt.hashpw(password.encode('utf-8'), salt)
            cursor.execute('UPDATE users SET password_hash = ? WHERE id = ?', (hashed, user_id))

        if is_admin is not None:
            cursor.execute('UPDATE users SET is_admin = ? WHERE id = ?', (is_admin, user_id))

        conn.commit()
        success = True
    except sqlite3.IntegrityError:
        success = False
    finally:
        conn.close()

    return success

def delete_user(user_id):
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute('DELETE FROM users WHERE id = ?', (user_id,))
    conn.commit()
    conn.close()
    return True

# --- Libraries ---

def get_all_libraries():
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute('SELECT id, name, path, type FROM libraries')
    libs = cursor.fetchall()
    conn.close()
    return libs

def get_library(lib_id):
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute('SELECT id, name, path, type FROM libraries WHERE id = ?', (lib_id,))
    lib = cursor.fetchone()
    conn.close()
    return lib

def create_library(name, path, lib_type):
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    try:
        cursor.execute('INSERT INTO libraries (name, path, type) VALUES (?, ?, ?)',
                       (name, path, lib_type))
        conn.commit()
        success = True
    except Exception as e:
        print(e)
        success = False
    finally:
        conn.close()
    return success

def update_library(lib_id, name, path, lib_type):
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    try:
        cursor.execute('UPDATE libraries SET name = ?, path = ?, type = ? WHERE id = ?',
                       (name, path, lib_type, lib_id))
        conn.commit()
        success = True
    except Exception:
        success = False
    finally:
        conn.close()
    return success

def delete_library(lib_id):
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute('DELETE FROM libraries WHERE id = ?', (lib_id,))
    conn.commit()
    conn.close()
    return True

# Initialize the DB on module load
init_db()
