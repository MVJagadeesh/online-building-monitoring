# app.py - Flask Backend for Building Monitoring System

from flask import Flask, render_template, request, jsonify, redirect, url_for
import sqlite3
import os
from datetime import datetime
from werkzeug.utils import secure_filename
import numpy as np
import json

app = Flask(__name__)
app.config['UPLOAD_FOLDER'] = 'static/uploads'
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB max
app.config['ALLOWED_EXTENSIONS'] = {'png', 'jpg', 'jpeg', 'gif'}

# Ensure upload folder exists
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

# Placeholder for CNN model
model = None

def load_model():
    """Load the CNN model for building classification"""
    global model
    model_path = 'building_model.h5'
    if os.path.exists(model_path):
        try:
            from tensorflow.keras.models import load_model as keras_load_model
            model = keras_load_model(model_path)
            print("Model loaded successfully")
        except Exception as e:
            print(f"Error loading model: {e}")
            model = None
    else:
        print("Model file not found. Using placeholder predictions.")
        model = None

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in app.config['ALLOWED_EXTENSIONS']

def get_db_connection():
    conn = sqlite3.connect('database.db')
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    """Initialize the database with required tables"""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    # Users table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT UNIQUE NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    # Images table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS images (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            image_path TEXT NOT NULL,
            upload_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            user_id INTEGER,
            FOREIGN KEY (user_id) REFERENCES users (id)
        )
    ''')
    
    # Predictions table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS predictions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            image_id INTEGER NOT NULL,
            result TEXT NOT NULL,
            confidence REAL NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (image_id) REFERENCES images (id)
        )
    ''')
    
    # Buildings table for map markers
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS buildings (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            address TEXT,
            latitude REAL NOT NULL,
            longitude REAL NOT NULL,
            status TEXT NOT NULL,
            confidence REAL,
            image_path TEXT,
            description TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    # Reports table for user submissions
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS reports (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            building_id INTEGER,
            reporter_name TEXT,
            reporter_email TEXT,
            report_type TEXT,
            description TEXT,
            status TEXT DEFAULT 'pending',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (building_id) REFERENCES buildings (id)
        )
    ''')
    
    conn.commit()
    
    # Insert sample buildings for demonstration
    cursor.execute('SELECT COUNT(*) FROM buildings')
    if cursor.fetchone()[0] == 0:
        sample_buildings = [
            ('City Mall', '123 Main Street', 28.6139, 77.2090, 'authorized', 0.95, None, 'Commercial complex with valid permits'),
            ('Green Tower', '456 Park Avenue', 28.6129, 77.2295, 'authorized', 0.92, None, 'Residential building - all approvals in place'),
            ('Sunrise Apartments', '789 Lake Road', 28.6219, 77.2150, 'unauthorized', 0.88, None, 'Construction without proper permits'),
            ('Tech Hub', '321 Innovation Drive', 28.6089, 77.2180, 'authorized', 0.97, None, 'IT park with environmental clearance'),
            ('Old Factory', '654 Industrial Area', 28.6179, 77.2050, 'unauthorized', 0.85, None, 'Illegal expansion beyond sanctioned area'),
            ('Metro Station Complex', '111 Transit Road', 28.6159, 77.2120, 'authorized', 0.99, None, 'Government infrastructure project'),
            ('Riverside Enclave', '222 River Bank', 28.6199, 77.2250, 'unauthorized', 0.91, None, 'Construction in restricted zone'),
            ('Heritage Building', '333 Old City', 28.6109, 77.2010, 'authorized', 0.94, None, 'Protected heritage structure'),
        ]
        cursor.executemany('''
            INSERT INTO buildings (name, address, latitude, longitude, status, confidence, image_path, description)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        ''', sample_buildings)
        conn.commit()
    
    conn.close()

def predict_building_status(image_path):
    """Predict if building is authorized or unauthorized"""
    global model
    
    if model is not None:
        try:
            from tensorflow.keras.preprocessing import image
            img = image.load_img(image_path, target_size=(224, 224))
            img_array = image.img_to_array(img)
            img_array = np.expand_dims(img_array, axis=0)
            img_array = img_array / 255.0
            
            prediction = model.predict(img_array)
            confidence = float(prediction[0][0])
            
            if confidence > 0.5:
                return 'Authorized', confidence
            else:
                return 'Unauthorized', 1 - confidence
        except Exception as e:
            print(f"Prediction error: {e}")
    
    # Placeholder prediction for demo - higher chance of Unauthorized for testing
    import random
    confidence = random.uniform(0.75, 0.98)
    # 70% chance of Unauthorized for demo/testing purposes
    status = random.choices(['Authorized', 'Unauthorized'], weights=[30, 70])[0]
    return status, confidence

# Routes
@app.route('/')
def index():
    return render_template('index.html')

@app.route('/map')
def map_view():
    return render_template('map.html')

@app.route('/upload', methods=['GET', 'POST'])
def upload():
    if request.method == 'POST':
        if 'image' not in request.files:
            return jsonify({'error': 'No image file provided'}), 400
        
        file = request.files['image']
        if file.filename == '':
            return jsonify({'error': 'No selected file'}), 400
        
        if file and allowed_file(file.filename):
            filename = secure_filename(file.filename)
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S_')
            filename = timestamp + filename
            filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
            file.save(filepath)
            
            # Get prediction
            result, confidence = predict_building_status(filepath)
            
            # Save to database
            conn = get_db_connection()
            cursor = conn.cursor()
            
            cursor.execute('INSERT INTO images (image_path) VALUES (?)', (filepath,))
            image_id = cursor.lastrowid
            
            cursor.execute('INSERT INTO predictions (image_id, result, confidence) VALUES (?, ?, ?)',
                         (image_id, result, confidence))
            
            conn.commit()
            conn.close()
            
            return redirect(url_for('result', image_id=image_id))
        
        return jsonify({'error': 'Invalid file type'}), 400
    
    return render_template('upload.html')

@app.route('/result/<int:image_id>')
def result(image_id):
    conn = get_db_connection()
    cursor = conn.cursor()
    
    cursor.execute('''
        SELECT i.image_path, p.result, p.confidence, p.created_at
        FROM images i
        JOIN predictions p ON i.id = p.image_id
        WHERE i.id = ?
    ''', (image_id,))
    
    data = cursor.fetchone()
    conn.close()
    
    if data:
        return render_template('result.html', 
                             image_path=data['image_path'],
                             result=data['result'],
                             confidence=round(data['confidence'] * 100, 2),
                             timestamp=data['created_at'])
    
    return 'Result not found', 404

@app.route('/api/buildings')
def get_buildings():
    """Get all buildings for map display"""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    cursor.execute('SELECT * FROM buildings ORDER BY created_at DESC')
    buildings = cursor.fetchall()
    conn.close()
    
    buildings_list = []
    for b in buildings:
        buildings_list.append({
            'id': b['id'],
            'name': b['name'],
            'address': b['address'],
            'latitude': b['latitude'],
            'longitude': b['longitude'],
            'status': b['status'],
            'confidence': b['confidence'],
            'description': b['description'],
            'image_path': b['image_path']
        })
    
    return jsonify(buildings_list)

@app.route('/api/buildings/search')
def search_buildings():
    """Search buildings by location or name"""
    query = request.args.get('q', '')
    lat = request.args.get('lat', type=float)
    lng = request.args.get('lng', type=float)
    radius = request.args.get('radius', 0.01, type=float)  # Default ~1km
    
    conn = get_db_connection()
    cursor = conn.cursor()
    
    if lat and lng:
        # Search by coordinates
        cursor.execute('''
            SELECT * FROM buildings 
            WHERE latitude BETWEEN ? AND ?
            AND longitude BETWEEN ? AND ?
        ''', (lat - radius, lat + radius, lng - radius, lng + radius))
    elif query:
        # Search by name or address
        cursor.execute('''
            SELECT * FROM buildings 
            WHERE name LIKE ? OR address LIKE ?
        ''', (f'%{query}%', f'%{query}%'))
    else:
        cursor.execute('SELECT * FROM buildings')
    
    buildings = cursor.fetchall()
    conn.close()
    
    buildings_list = []
    for b in buildings:
        buildings_list.append({
            'id': b['id'],
            'name': b['name'],
            'address': b['address'],
            'latitude': b['latitude'],
            'longitude': b['longitude'],
            'status': b['status'],
            'confidence': b['confidence'],
            'description': b['description']
        })
    
    return jsonify(buildings_list)

@app.route('/api/buildings/add', methods=['POST'])
def add_building():
    """Add a new building with image analysis"""
    data = request.form
    
    name = data.get('name')
    address = data.get('address')
    latitude = data.get('latitude', type=float)
    longitude = data.get('longitude', type=float)
    description = data.get('description', '')
    
    image_path = None
    status = 'pending'
    confidence = 0.0
    
    if 'image' in request.files:
        file = request.files['image']
        if file and allowed_file(file.filename):
            filename = secure_filename(file.filename)
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S_')
            filename = timestamp + filename
            image_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
            file.save(image_path)
            
            # Analyze building
            status, confidence = predict_building_status(image_path)
            status = status.lower()
    
    conn = get_db_connection()
    cursor = conn.cursor()
    
    cursor.execute('''
        INSERT INTO buildings (name, address, latitude, longitude, status, confidence, image_path, description)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
    ''', (name, address, latitude, longitude, status, confidence, image_path, description))
    
    building_id = cursor.lastrowid
    conn.commit()
    conn.close()
    
    return jsonify({
        'success': True,
        'building_id': building_id,
        'status': status,
        'confidence': confidence
    })

@app.route('/api/buildings/<int:building_id>')
def get_building(building_id):
    """Get single building details"""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    cursor.execute('SELECT * FROM buildings WHERE id = ?', (building_id,))
    building = cursor.fetchone()
    conn.close()
    
    if building:
        return jsonify({
            'id': building['id'],
            'name': building['name'],
            'address': building['address'],
            'latitude': building['latitude'],
            'longitude': building['longitude'],
            'status': building['status'],
            'confidence': building['confidence'],
            'description': building['description'],
            'image_path': building['image_path']
        })
    
    return jsonify({'error': 'Building not found'}), 404

@app.route('/api/report', methods=['POST'])
def submit_report():
    """Submit a report for a building"""
    data = request.json
    
    conn = get_db_connection()
    cursor = conn.cursor()
    
    cursor.execute('''
        INSERT INTO reports (building_id, reporter_name, reporter_email, report_type, description)
        VALUES (?, ?, ?, ?, ?)
    ''', (data.get('building_id'), data.get('reporter_name'), data.get('reporter_email'),
          data.get('report_type'), data.get('description')))
    
    report_id = cursor.lastrowid
    conn.commit()
    conn.close()
    
    return jsonify({'success': True, 'message': 'Report submitted successfully', 'report_id': report_id})

@app.route('/api/complaint', methods=['POST'])
def submit_complaint():
    """Submit a complaint to authorities (CPGRAMS, Municipal, Email)"""
    data = request.json
    
    conn = get_db_connection()
    cursor = conn.cursor()
    
    # Create complaints table if not exists
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS complaints (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            complainant_name TEXT,
            complainant_email TEXT,
            complainant_phone TEXT,
            building_location TEXT,
            authority TEXT,
            authority_email TEXT,
            complaint_details TEXT,
            image_path TEXT,
            prediction_result TEXT,
            confidence TEXT,
            status TEXT DEFAULT 'submitted',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    cursor.execute('''
        INSERT INTO complaints (
            complainant_name, complainant_email, complainant_phone,
            building_location, authority, authority_email,
            complaint_details, image_path, prediction_result, confidence
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    ''', (
        data.get('complainant_name'),
        data.get('complainant_email'),
        data.get('complainant_phone'),
        data.get('building_location'),
        data.get('authority'),
        data.get('authority_email'),
        data.get('details'),
        data.get('image_path'),
        data.get('prediction_result'),
        data.get('confidence')
    ))
    
    complaint_id = cursor.lastrowid
    conn.commit()
    conn.close()
    
    return jsonify({
        'success': True,
        'message': 'Complaint logged successfully',
        'complaint_id': complaint_id
    })

@app.route('/api/complaints')
def get_complaints():
    """Get all complaints"""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    cursor.execute('''
        SELECT * FROM complaints ORDER BY created_at DESC
    ''')
    
    complaints = cursor.fetchall()
    conn.close()
    
    complaints_list = []
    for c in complaints:
        complaints_list.append({
            'id': c['id'],
            'complainant_name': c['complainant_name'],
            'complainant_email': c['complainant_email'],
            'building_location': c['building_location'],
            'authority': c['authority'],
            'authority_email': c['authority_email'],
            'status': c['status'],
            'created_at': c['created_at']
        })
    
    return jsonify(complaints_list)

@app.route('/api/statistics')
def get_statistics():
    """Get overall statistics"""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    cursor.execute('SELECT COUNT(*) as total FROM buildings')
    total = cursor.fetchone()['total']
    
    cursor.execute("SELECT COUNT(*) as authorized FROM buildings WHERE status = 'authorized'")
    authorized = cursor.fetchone()['authorized']
    
    cursor.execute("SELECT COUNT(*) as unauthorized FROM buildings WHERE status = 'unauthorized'")
    unauthorized = cursor.fetchone()['unauthorized']
    
    cursor.execute("SELECT COUNT(*) as pending FROM reports WHERE status = 'pending'")
    pending_reports = cursor.fetchone()['pending']
    
    conn.close()
    
    return jsonify({
        'total_buildings': total,
        'authorized': authorized,
        'unauthorized': unauthorized,
        'pending_reports': pending_reports
    })

@app.route('/dashboard')
def dashboard():
    return render_template('dashboard.html')

@app.route('/reports')
def reports():
    return render_template('reports.html')

@app.route('/api/reports')
def get_reports():
    """Get all reports"""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    cursor.execute('''
        SELECT r.*, b.name as building_name, b.address as building_address
        FROM reports r
        LEFT JOIN buildings b ON r.building_id = b.id
        ORDER BY r.created_at DESC
    ''')
    
    reports = cursor.fetchall()
    conn.close()
    
    reports_list = []
    for r in reports:
        reports_list.append({
            'id': r['id'],
            'building_id': r['building_id'],
            'building_name': r['building_name'],
            'building_address': r['building_address'],
            'reporter_name': r['reporter_name'],
            'reporter_email': r['reporter_email'],
            'report_type': r['report_type'],
            'description': r['description'],
            'status': r['status'],
            'created_at': r['created_at']
        })
    
    return jsonify(reports_list)

if __name__ == '__main__':
    init_db()
    load_model()
    app.run(debug=True, host='0.0.0.0', port=5000)
