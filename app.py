from flask import Flask, render_template, request, redirect, url_for, flash, session
import tensorflow as tf
from tensorflow.keras.models import load_model
from tensorflow.keras.preprocessing import image
from tensorflow.keras.metrics import AUC
import numpy as np
from tensorflow.keras.utils import to_categorical
import matplotlib.pyplot as plt
import pickle
import pandas as pd
import os
from database import (add_user, verify_user, add_prediction, 
                     add_uploaded_image, get_user_predictions, get_user_uploads,
                     get_prediction_by_id)
# Add import for sqlite3
import sqlite3
import cv2

app = Flask(__name__)
app.secret_key = 'your-secret-key-here'  # Required for session management

dependencies = {
    'auc_roc': AUC
}

verbose_name = {
    0: 'Normal',
    1: 'Tumor',
}

models = load_model(
    "C:/Users/Asus/OneDrive/Desktop/kidney/JPPY2311-Kidney Cancer Detection using Deep Learning/CODE/model/Structure Model/kidneys.h5"
)

model = load_model(
    r"C:\Users\Asus\OneDrive\Desktop\kidney\JPPY2311-Kidney Cancer Detection using Deep Learning\CODE\model\Unstructure Model(image)\kidney.h5"
)
sc = pickle.load(open('model/Structure Model/StandardScaler.pk', 'rb'))

# Print all layer names and sublayers for Grad-CAM debugging
print('Model layers:')
for i, layer in enumerate(model.layers):
    print(i, layer.name)
    if hasattr(layer, 'layers'):
        for j, sublayer in enumerate(layer.layers):
            print(f'  {i}.{j} {sublayer.name}')

def predict_label(img_path):
    test_image = image.load_img(img_path, target_size=(200,200))
    test_image = image.img_to_array(test_image)/255.0
    test_image = test_image.reshape(1, 200,200,3)

    predict_x = model.predict(test_image) 
    classes_x = np.argmax(predict_x, axis=1)
    confidence = float(np.max(predict_x))
    
    return verbose_name[classes_x[0]], confidence

# Remove grad_cam and all advanced explainability code

@app.route("/")
@app.route("/first")
def first():
    return render_template('first.html')

@app.route("/login", methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        user = verify_user(username, password)
        if user:
            session['user_id'] = user['id']
            session['username'] = user['username']
            return redirect(url_for('index'))
        else:
            flash('Invalid username or password')
    return render_template('login.html')

@app.route("/register", methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        email = request.form.get('email')
        
        if add_user(username, password, email):
            flash('Registration successful! Please login.')
            return redirect(url_for('login'))
        else:
            flash('Username already exists')
    return render_template('register.html')

@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for('first'))

@app.route("/index")
def index():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    return render_template("index.html")

@app.route("/patient_form", methods=['GET', 'POST'])
def patient_form():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    
    if request.method == 'POST':
        # Store patient data in session for the next step
        session['patient_data'] = {
            'name': request.form.get('patient_name'),
            'age': request.form.get('patient_age'),
            'gender': request.form.get('patient_gender'),
            'blood_group': request.form.get('patient_blood_group'),
            'city': request.form.get('patient_city'),
            'address': request.form.get('patient_address'),
            'mobile': request.form.get('patient_mobile'),
            'email': request.form.get('patient_email'),
            'emergency_contact': request.form.get('patient_emergency_contact'),
            'medical_history': request.form.get('patient_medical_history')
        }
        
        # Handle profile picture upload
        if 'patient_profile_pic' in request.files:
            profile_pic = request.files['patient_profile_pic']
            if profile_pic and profile_pic.filename:
                filename = f"profile_{session['user_id']}_{profile_pic.filename}"
                save_path = os.path.join("static", "profiles", filename)
                os.makedirs(os.path.dirname(save_path), exist_ok=True)
                profile_pic.save(save_path)
                session['patient_data']['profile_pic'] = f"profiles/{filename}"
        
        return redirect(url_for('upload_xray'))
    
    return render_template('patient_form.html')

@app.route("/upload_xray", methods=['GET', 'POST'])
def upload_xray():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    
    if 'patient_data' not in session:
        return redirect(url_for('patient_form'))
    
    if request.method == 'POST':
        img = request.files['my_image']
        if img:
            img_path = f"tests/{img.filename}"
            save_path = os.path.join("static", "tests", img.filename)
            img.save(save_path)
            prediction_result, confidence = predict_label(save_path)
            
            # Add prediction with patient data
            add_prediction(
                session['user_id'],
                img_path,
                prediction_result,
                confidence,
                'image',
                session['patient_data']
            )
            add_uploaded_image(
                session['user_id'],
                img.filename,
                img_path
            )
            
            # Get patient data before clearing session
            patient_data = session.get('patient_data', {})
            
            # Clear patient data from session after getting it
            session.pop('patient_data', None)
            
            return render_template("prediction.html", 
                                 prediction=prediction_result,
                                 confidence=confidence,
                                 img_path=url_for('static', filename=img_path),
                                 patient_data=patient_data)
    
    return render_template('upload_xray.html')

@app.route("/submit", methods=['GET', 'POST'])
def get_output():
    if 'user_id' not in session:
        return redirect(url_for('login'))
        
    if request.method == 'POST':
        img = request.files['my_image']
        if img:
            img_path = f"tests/{img.filename}"
            save_path = os.path.join("static", "tests", img.filename)
            img.save(save_path)
            prediction_result, confidence = predict_label(save_path)
            add_prediction(
                session['user_id'],
                img_path,
                prediction_result,
                confidence,
                'image'
            )
            add_uploaded_image(
                session['user_id'],
                img.filename,
                img_path
            )
            return render_template("prediction.html", 
                                 prediction=prediction_result,
                                 confidence=confidence,
                                 img_path=url_for('static', filename=img_path),
                                 patient_data=None)
    return render_template("index.html")

@app.route("/history")
def history():
    if 'user_id' not in session:
        return redirect(url_for('login'))
        
    predictions = get_user_predictions(session['user_id'])
    uploads = get_user_uploads(session['user_id'])
    return render_template('history.html', 
                         predictions=predictions,
                         uploads=uploads)

@app.route("/chart")
def chart():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    return render_template('chart.html')

@app.route("/performance")
def performance():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    return render_template('performance.html')

@app.route('/upload')
def upload():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    return render_template('upload.html')

@app.route('/preview', methods=["POST"])
def preview():
    if 'user_id' not in session:
        return redirect(url_for('login'))
        
    if request.method == 'POST':
        dataset = request.files['datasetfile']
        
        # Check if file was uploaded
        if not dataset or dataset.filename == '':
            flash('No file selected')
            return redirect(url_for('upload'))
        
        # Check file extension
        if not dataset.filename.lower().endswith('.csv'):
            flash('Please upload a valid CSV file')
            return redirect(url_for('upload'))
        
        # Check if file is empty
        dataset.seek(0, 2)  # Go to end of file
        file_size = dataset.tell()
        dataset.seek(0)  # Go back to beginning
        
        if file_size == 0:
            flash('The uploaded file is empty.')
            return redirect(url_for('upload'))
        
        try:
            # Try UTF-8 first, then fallback to other encodings
            df = pd.read_csv(dataset, encoding='utf-8')
        except UnicodeDecodeError:
            try:
                # Try with latin-1 encoding
                df = pd.read_csv(dataset, encoding='latin-1')
            except UnicodeDecodeError:
                try:
                    # Final fallback to cp1252 (Windows default)
                    df = pd.read_csv(dataset, encoding='cp1252')
                except UnicodeDecodeError:
                    flash('Unable to read the CSV file. Please check the file encoding.')
                    return redirect(url_for('upload'))
        except pd.errors.EmptyDataError:
            flash('The uploaded file is empty or contains no valid data.')
            return redirect(url_for('upload'))
        except Exception as e:
            flash(f'Error reading the CSV file: {str(e)}')
            return redirect(url_for('upload'))
        
        # Check if dataframe is empty or has no columns
        if df.empty or len(df.columns) == 0:
            flash('The uploaded file appears to be empty or contains no valid data.')
            return redirect(url_for('upload'))
        
        # Check if 'id' or 'Id' column exists (case insensitive)
        id_column = None
        for col in df.columns:
            if col.lower() == 'id':
                id_column = col
                break
        
        if id_column is None:
            flash('The CSV file must contain an "id" column.')
            return redirect(url_for('upload'))
        
        try:
            df.set_index(id_column, inplace=True)
        except Exception as e:
            flash(f'Error processing the CSV file: {str(e)}')
            return redirect(url_for('upload'))
        
        return render_template("preview.html", df_view=df)

@app.route('/predictions', methods=['GET', 'POST'])
def predictions():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    return render_template('predictions.html')

@app.route('/predict', methods=['POST'])
def predict():
    if 'user_id' not in session:
        return redirect(url_for('login'))
        
    int_feature = [x for x in request.form.values()]
    prediction = models.predict(sc.transform(np.array([int_feature])))
    
    result = "Abnormal" if prediction > 0.5 else "Normal"
    confidence = float(prediction[0][0])
    
    # Save prediction to database
    add_prediction(
        session['user_id'],
        None,  # No image path for numerical predictions
        result,
        confidence,
        'numerical'
    )
    
    return render_template('predictions.html', 
                         prediction_text=result,
                         confidence=confidence)

@app.route('/performances')
def performances():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    return render_template('performances.html')

@app.route('/delete_predictions', methods=['POST'])
def delete_predictions():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    conn = sqlite3.connect('kidney_cancer.db')
    cursor = conn.cursor()
    # Handle single delete button
    if 'delete_single' in request.form:
        pred_id = request.form['delete_single']
        cursor.execute('DELETE FROM predictions WHERE id = ? AND user_id = ?', (pred_id, session['user_id']))
    else:
        ids = request.form.getlist('prediction_ids')
        if ids:
            cursor.executemany('DELETE FROM predictions WHERE id = ? AND user_id = ?', [(i, session['user_id']) for i in ids])
    conn.commit()
    conn.close()
    return redirect(url_for('history'))

@app.route('/clear_all_history', methods=['POST'])
def clear_all_history():
    """Clear all history for the current user"""
    if 'user_id' not in session:
        return redirect(url_for('login'))
    
    conn = sqlite3.connect('kidney_cancer.db')
    cursor = conn.cursor()
    
    try:
        # Clear all predictions for this user
        cursor.execute('DELETE FROM predictions WHERE user_id = ?', (session['user_id'],))
        predictions_deleted = cursor.rowcount
        
        # Clear all uploaded images for this user
        cursor.execute('DELETE FROM uploaded_images WHERE user_id = ?', (session['user_id'],))
        uploads_deleted = cursor.rowcount
        
        conn.commit()
        
        flash(f'Cleared {predictions_deleted} predictions and {uploads_deleted} uploads')
        
    except Exception as e:
        flash(f'Error clearing history: {str(e)}')
        conn.rollback()
    finally:
        conn.close()
    
    return redirect(url_for('history'))

@app.route("/download_report/<int:prediction_id>")
def download_report(prediction_id):
    if 'user_id' not in session:
        return redirect(url_for('login'))
    
    prediction = get_prediction_by_id(prediction_id)
    if not prediction or prediction['user_id'] != session['user_id']:
        flash('Report not found')
        return redirect(url_for('history'))
    
    return render_template('report_template.html', prediction=prediction)

@app.route("/view_prediction/<int:prediction_id>")
def view_prediction(prediction_id):
    if 'user_id' not in session:
        return redirect(url_for('login'))
    
    prediction = get_prediction_by_id(prediction_id)
    if not prediction or prediction['user_id'] != session['user_id']:
        flash('Prediction not found')
        return redirect(url_for('history'))
    
    # Convert prediction row to patient_data format for the template
    patient_data = None
    if prediction.get('patient_name'):
        patient_data = {
            'name': prediction['patient_name'],
            'age': prediction['patient_age'],
            'gender': prediction['patient_gender'],
            'blood_group': prediction['patient_blood_group'],
            'city': prediction['patient_city'],
            'address': prediction['patient_address'],
            'mobile': prediction['patient_mobile'],
            'profile_pic': prediction['patient_profile_pic'],
            'email': prediction['patient_email'],
            'emergency_contact': prediction['patient_emergency_contact'],
            'medical_history': prediction['patient_medical_history']
        }
    
    return render_template("prediction.html", 
                         prediction=prediction['prediction_result'],
                         confidence=prediction['confidence'],
                         img_path=url_for('static', filename=prediction['image_path']) if prediction['image_path'] else None,
                         patient_data=patient_data)

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)


	

	


