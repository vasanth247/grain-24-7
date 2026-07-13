import os
os.environ['TF_USE_LEGACY_KERAS'] = '1'
os.environ['TF_ENABLE_ONEDNN_OPTS'] = '0'

import cv2
import numpy as np
from flask import Flask, render_template, request, redirect, url_for, flash, session
import smtplib
from email.message import EmailMessage
from tensorflow.keras.preprocessing import image
from tensorflow.keras.models import model_from_json
from werkzeug.utils import secure_filename
import sqlite3 # Database-kaga add panniruken

app = Flask(__name__)
app.secret_key = "vasanth_secret_key"
UPLOAD_FOLDER = 'static/uploads'
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

# ---------------- DATABASE INITIALIZATION ----------------
def init_db():
    conn = sqlite3.connect('farmers.db')
    c = conn.cursor()
    # Users table create pandrom (id, fullname, email, password)
    c.execute('''CREATE TABLE IF NOT EXISTS users
                 (id INTEGER PRIMARY KEY AUTOINCREMENT,
                  fullname TEXT NOT NULL,
                  email TEXT UNIQUE NOT NULL,
                  password TEXT NOT NULL)''')
    conn.commit()
    conn.close()

# App start aagum pothu DB create aagidum
init_db()

# ---------------- LOAD MODEL ----------------
json_file = open('model1.json', 'r')
loaded_model_json = json_file.read()
json_file.close()

loaded_model = model_from_json(loaded_model_json)
loaded_model.load_weights("model1.h5")
print("Loaded model from disk successfully!")

loaded_model.compile(
    optimizer='adam',
    loss='categorical_crossentropy',
    metrics=['accuracy']
)

# ---------------- EMAIL ALERT FUNCTION ----------------
def send_email(prediction, img_path):
    try:
        msg = EmailMessage()
        msg.set_content(f"""Hello Admin,

🚨 URGENT: Crop Health Alert

Our AI Grain Quality Check system has detected an anomaly in a recent crop upload. Immediate attention is required to prevent further crop damage and assist the farmer.

📌 Detection Details:
- Crop Condition: {prediction.replace('_', ' ').title()}
- Status: Unhealthy / Needs Attention

⚠️ Recommended Actions for the Farmer:
1. Inspection: Physically inspect the crops for signs of fungal infections, bacterial diseases, or pest attacks.
2. Treatment: Apply the appropriate fungicides or bio-pesticides immediately.
3. Nutrition: Temporarily reduce Urea usage and increase Potassium-based fertilizers to boost plant immunity.
4. Environment: Ensure proper water drainage and adequate spacing between crops.

Please reach out to the respective farmer with these recommendations as soon as possible to ensure a healthy harvest.

Best Regards,
Farmers Portal AI System 🌱
""")
        msg['Subject'] = "Crop Health Alert - Action Required"
        msg['From'] = "vasanth2473@gmail.com" 
        msg['To'] = "vasanth2473@gmail.com"        
        
        with open(img_path, 'rb') as img_file:
            img_data = img_file.read()
            img_name = os.path.basename(img_path)
            img_ext = img_name.split('.')[-1].lower()
            if img_ext == 'jpg':
                img_ext = 'jpeg'
            msg.add_attachment(img_data, maintype='image', subtype=img_ext, filename=img_name)

        server = smtplib.SMTP('smtp.gmail.com', 587)
        server.starttls()
        server.login("vasanth2473@gmail.com", "xsfqavqjnzmdhdbc")
        server.send_message(msg)
        server.quit()
        
        print("Alert Email sent to admin successfully with Image!")
    except Exception as e:
        print("Email error:", e)

# ---------------- PREDICTION FUNCTION ----------------
def predict_image(img_path):
    test_image = image.load_img(img_path, target_size=(128, 128))
    test_image = image.img_to_array(test_image)
    test_image = np.expand_dims(test_image, axis=0)

    result = loaded_model.predict(test_image)

    a = np.round(result[0][0])
    b = np.round(result[0][1])
    c = np.round(result[0][2])
    d = np.round(result[0][3])

    if a == 1:
        return 'rice_abnormal'
    elif b == 1:
        return 'rice_normal'
    elif c == 1:
        return 'wheat_abnormal'
    elif d == 1:
        return 'wheat_normal'
    return 'unknown'

# ---------------- ROUTES ----------------

# 1. Login Page (Front Page with DB check)
@app.route('/', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form.get('username') # Namma form-la username idhil email varum
        password = request.form.get('password')
        
        # Database-la check pandrom
        conn = sqlite3.connect('farmers.db')
        c = conn.cursor()
        c.execute("SELECT * FROM users WHERE email=? AND password=?", (username, password))
        user = c.fetchone()
        conn.close()
        
        if user:
            session['user'] = user[1] # Login success aana fullname-a session-la vaikrom
            return redirect(url_for('home'))
            
        else:
            return "<script>alert('Invalid Email or Password! Please try again.'); window.location.href='/';</script>"
            
    return render_template('login.html')

# 2. Register Page (Save to DB)
@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        fullname = request.form.get('fullname')
        email = request.form.get('email')
        password = request.form.get('password')
        
        try:
            # Database-la insert pandrom
            conn = sqlite3.connect('farmers.db')
            c = conn.cursor()
            c.execute("INSERT INTO users (fullname, email, password) VALUES (?, ?, ?)", (fullname, email, password))
            conn.commit()
            conn.close()
            
            return "<script>alert('Registration Successful! Please login.'); window.location.href='/';</script>"
        except sqlite3.IntegrityError:
            # Orey email thirumba vantha error kaatum
            return "<script>alert('Email already registered! Please login.'); window.location.href='/register';</script>"
            
    return render_template('register.html')

# 3. Main Dashboard
@app.route('/home')
def home():
    if 'user' not in session:
        return redirect(url_for('login'))
    return render_template('index.html')

@app.route('/upload', methods=['POST'])
def upload():
    if 'file' not in request.files:
        return redirect(request.url)
    file = request.files['file']
    if file.filename == '':
        return redirect(request.url)
    
    if file:
        filename = secure_filename(file.filename)
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        file.save(filepath)
        
        prediction = predict_image(filepath)
        
        if 'abnormal' in prediction:
            send_email(prediction, filepath)
            
        return render_template('result.html', prediction=prediction, img_path=filepath)

@app.route('/bulk_check', methods=['GET', 'POST'])
def bulk_check():
    if request.method == 'POST':
        files = request.files.getlist('files')
        results = []
        abnormal_count = 0
        for file in files:
            if file and file.filename != '':
                filename = secure_filename(file.filename)
                filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
                file.save(filepath)
                pred = predict_image(filepath)
                results.append({'file': filename, 'prediction': pred, 'path': filepath})
                if 'abnormal' in pred:
                    abnormal_count += 1
        
        total = len(results)
        if total > 0:
            health_percentage = ((total - abnormal_count) / total) * 100
            if health_percentage == 100:
                grade = "1st Quality (Premium) 🌟"
            elif health_percentage >= 50:
                grade = "2nd Quality (Standard) ⭐"
            else:
                grade = "Poor Quality (Needs Attention) ⚠️"
        else:
            grade = "No images processed"
            
        return render_template('bulk_result.html', results=results, grade=grade)
    return render_template('bulk_check.html')

if __name__ == '__main__':
    app.run(debug=True, threaded=False)