import sqlite3
from datetime import datetime
import os
from werkzeug.security import generate_password_hash, check_password_hash

def get_db_connection():
    conn = sqlite3.connect('kidney_cancer.db')
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_db_connection()
    cursor = conn.cursor()

    # Create Users table
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT UNIQUE NOT NULL,
        password TEXT NOT NULL,
        email TEXT UNIQUE,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
    ''')

    # Create Predictions table with patient bio-data
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS predictions (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER,
        image_path TEXT,
        prediction_result TEXT,
        confidence FLOAT,
        prediction_type TEXT,
        patient_name TEXT,
        patient_age INTEGER,
        patient_gender TEXT,
        patient_blood_group TEXT,
        patient_city TEXT,
        patient_address TEXT,
        patient_mobile TEXT,
        patient_profile_pic TEXT,
        patient_email TEXT,
        patient_emergency_contact TEXT,
        patient_medical_history TEXT,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (user_id) REFERENCES users (id)
    )
    ''')

    # Create Uploaded Images table
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS uploaded_images (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER,
        filename TEXT NOT NULL,
        file_path TEXT NOT NULL,
        upload_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (user_id) REFERENCES users (id)
    )
    ''')

    conn.commit()
    conn.close()

def add_user(username, password, email=None):
    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        hashed_password = generate_password_hash(password)
        cursor.execute('''
        INSERT INTO users (username, password, email)
        VALUES (?, ?, ?)
        ''', (username, hashed_password, email))
        conn.commit()
        return True
    except sqlite3.IntegrityError:
        return False
    finally:
        conn.close()

def verify_user(username, password):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute('SELECT * FROM users WHERE username = ?', (username,))
    user = cursor.fetchone()
    conn.close()
    
    if user and check_password_hash(user['password'], password):
        return user
    return None

def add_prediction(user_id, image_path, prediction_result, confidence, prediction_type, 
                  patient_data=None):
    conn = get_db_connection()
    cursor = conn.cursor()
    
    if patient_data:
        cursor.execute('''
        INSERT INTO predictions (user_id, image_path, prediction_result, confidence, prediction_type,
                               patient_name, patient_age, patient_gender, patient_blood_group,
                               patient_city, patient_address, patient_mobile, patient_profile_pic,
                               patient_email, patient_emergency_contact, patient_medical_history)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', (user_id, image_path, prediction_result, confidence, prediction_type,
              patient_data.get('name'), patient_data.get('age'), patient_data.get('gender'),
              patient_data.get('blood_group'), patient_data.get('city'), patient_data.get('address'),
              patient_data.get('mobile'), patient_data.get('profile_pic'), patient_data.get('email'),
              patient_data.get('emergency_contact'), patient_data.get('medical_history')))
    else:
        cursor.execute('''
        INSERT INTO predictions (user_id, image_path, prediction_result, confidence, prediction_type)
        VALUES (?, ?, ?, ?, ?)
        ''', (user_id, image_path, prediction_result, confidence, prediction_type))
    
    conn.commit()
    conn.close()

def add_uploaded_image(user_id, filename, file_path):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute('''
    INSERT INTO uploaded_images (user_id, filename, file_path)
    VALUES (?, ?, ?)
    ''', (user_id, filename, file_path))
    conn.commit()
    conn.close()

def get_user_predictions(user_id):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute('''
    SELECT * FROM predictions 
    WHERE user_id = ? 
    ORDER BY created_at DESC
    ''', (user_id,))
    predictions = cursor.fetchall()
    conn.close()
    return predictions

def get_user_uploads(user_id):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute('''
    SELECT * FROM uploaded_images 
    WHERE user_id = ? 
    ORDER BY upload_date DESC
    ''', (user_id,))
    uploads = cursor.fetchall()
    conn.close()
    return uploads

def get_prediction_by_id(prediction_id):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute('SELECT * FROM predictions WHERE id = ?', (prediction_id,))
    prediction = cursor.fetchone()
    conn.close()
    return prediction

# Initialize the database when the module is imported
init_db()

print(os.path.abspath('kidney_cancer.db')) 