# init_db.py - Database Initialization Script

import sqlite3
import os

def init_database():
    """Initialize the SQLite database with all required tables"""
    
    # Remove existing database for fresh start (optional)
    if os.path.exists('database.db'):
        print("Existing database found. Backing up...")
        os.rename('database.db', 'database_backup.db')
    
    conn = sqlite3.connect('database.db')
    cursor = conn.cursor()
    
    print("Creating tables...")
    
    # Users table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT UNIQUE NOT NULL,
            password_hash TEXT,
            role TEXT DEFAULT 'user',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            last_login TIMESTAMP
        )
    ''')
    print("✓ Users table created")
    
    # Images table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS images (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            image_path TEXT NOT NULL,
            original_filename TEXT,
            file_size INTEGER,
            upload_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            user_id INTEGER,
            latitude REAL,
            longitude REAL,
            FOREIGN KEY (user_id) REFERENCES users (id)
        )
    ''')
    print("✓ Images table created")
    
    # Predictions table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS predictions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            image_id INTEGER NOT NULL,
            result TEXT NOT NULL,
            confidence REAL NOT NULL,
            model_version TEXT DEFAULT 'v1.0',
            processing_time REAL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (image_id) REFERENCES images (id)
        )
    ''')
    print("✓ Predictions table created")
    
    # Buildings table for map markers
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS buildings (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            address TEXT,
            city TEXT,
            state TEXT,
            pincode TEXT,
            latitude REAL NOT NULL,
            longitude REAL NOT NULL,
            status TEXT NOT NULL CHECK(status IN ('authorized', 'unauthorized', 'pending', 'under_review')),
            confidence REAL,
            building_type TEXT,
            floors INTEGER,
            area_sqft REAL,
            construction_year INTEGER,
            permit_number TEXT,
            image_path TEXT,
            description TEXT,
            verified_by INTEGER,
            verified_at TIMESTAMP,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (verified_by) REFERENCES users (id)
        )
    ''')
    print("✓ Buildings table created")
    
    # Reports table for user submissions
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS reports (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            building_id INTEGER,
            reporter_name TEXT,
            reporter_email TEXT,
            reporter_phone TEXT,
            report_type TEXT CHECK(report_type IN ('illegal_construction', 'permit_violation', 'safety_concern', 'environmental', 'other')),
            description TEXT,
            evidence_path TEXT,
            status TEXT DEFAULT 'pending' CHECK(status IN ('pending', 'investigating', 'resolved', 'dismissed')),
            priority TEXT DEFAULT 'medium' CHECK(priority IN ('low', 'medium', 'high', 'critical')),
            assigned_to INTEGER,
            resolution_notes TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            resolved_at TIMESTAMP,
            FOREIGN KEY (building_id) REFERENCES buildings (id),
            FOREIGN KEY (assigned_to) REFERENCES users (id)
        )
    ''')
    print("✓ Reports table created")
    
    # Audit log table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS audit_log (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            action TEXT NOT NULL,
            table_name TEXT,
            record_id INTEGER,
            old_values TEXT,
            new_values TEXT,
            ip_address TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users (id)
        )
    ''')
    print("✓ Audit log table created")
    
    # Zones/Areas table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS zones (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            zone_type TEXT CHECK(zone_type IN ('residential', 'commercial', 'industrial', 'agricultural', 'restricted', 'mixed')),
            boundary_coords TEXT,
            max_floors INTEGER,
            max_area_sqft REAL,
            restrictions TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    print("✓ Zones table created")
    
    conn.commit()
    
    # Insert sample data
    print("\nInserting sample data...")
    
    # Sample users
    sample_users = [
        ('Admin User', 'admin@buildingmonitor.com', 'admin'),
        ('Inspector John', 'john@buildingmonitor.com', 'inspector'),
        ('Public User', 'user@example.com', 'user')
    ]
    cursor.executemany('INSERT OR IGNORE INTO users (name, email, role) VALUES (?, ?, ?)', sample_users)
    print("✓ Sample users inserted")
    
    # Sample buildings across different cities
    sample_buildings = [
        # Delhi
        ('Connaught Place Mall', '14 Connaught Place', 'New Delhi', 'Delhi', '110001', 28.6315, 77.2167, 'authorized', 0.95, 'commercial', 5, 50000, 2010, 'DL-CP-2010-001', 'Major commercial complex with all valid permits'),
        ('India Gate View Apartments', 'Rajpath Area', 'New Delhi', 'Delhi', '110001', 28.6129, 77.2295, 'authorized', 0.92, 'residential', 12, 80000, 2015, 'DL-IG-2015-045', 'Premium residential complex'),
        ('Chandni Chowk Extension', 'Old Delhi Market', 'New Delhi', 'Delhi', '110006', 28.6506, 77.2334, 'unauthorized', 0.88, 'commercial', 3, 5000, 2020, None, 'Illegal commercial extension in heritage zone'),
        ('Nehru Place Tech Hub', 'Nehru Place', 'New Delhi', 'Delhi', '110019', 28.5494, 77.2516, 'authorized', 0.97, 'commercial', 8, 100000, 2018, 'DL-NP-2018-102', 'IT office complex'),
        ('Yamuna Bank Encroachment', 'Yamuna Flood Plain', 'New Delhi', 'Delhi', '110091', 28.6179, 77.2850, 'unauthorized', 0.91, 'residential', 2, 2000, 2022, None, 'Illegal construction on flood plain'),
        
        # Mumbai
        ('Bandra Kurla Complex Tower', 'BKC Main Road', 'Mumbai', 'Maharashtra', '400051', 19.0596, 72.8656, 'authorized', 0.98, 'commercial', 25, 200000, 2019, 'MH-BKC-2019-088', 'Premium office tower'),
        ('Dharavi Redevelopment Block', 'Dharavi', 'Mumbai', 'Maharashtra', '400017', 19.0380, 72.8526, 'under_review', 0.65, 'residential', 4, 15000, 2021, None, 'Part of slum redevelopment project'),
        ('Marine Drive Heritage', 'Marine Drive', 'Mumbai', 'Maharashtra', '400020', 18.9432, 72.8235, 'authorized', 0.99, 'residential', 6, 30000, 1940, 'MH-MD-HERITAGE-001', 'Protected Art Deco building'),
        
        # Bangalore
        ('Whitefield IT Park', 'ITPL Main Road', 'Bangalore', 'Karnataka', '560066', 12.9698, 77.7500, 'authorized', 0.96, 'commercial', 15, 150000, 2016, 'KA-WF-2016-234', 'Major IT park campus'),
        ('Koramangala Illegal Extension', '5th Block Koramangala', 'Bangalore', 'Karnataka', '560095', 12.9352, 77.6245, 'unauthorized', 0.84, 'commercial', 4, 8000, 2023, None, 'Unauthorized floor addition'),
        ('Electronic City Phase 2', 'Electronic City', 'Bangalore', 'Karnataka', '560100', 12.8456, 77.6603, 'authorized', 0.94, 'commercial', 10, 75000, 2017, 'KA-EC-2017-156', 'Tech company headquarters'),
        
        # Chennai
        ('OMR Tech Corridor', 'Old Mahabalipuram Road', 'Chennai', 'Tamil Nadu', '600096', 12.9165, 80.2275, 'authorized', 0.93, 'commercial', 12, 90000, 2018, 'TN-OMR-2018-067', 'IT corridor development'),
        ('Marina Beach Encroachment', 'Marina Beach Road', 'Chennai', 'Tamil Nadu', '600001', 13.0500, 80.2824, 'unauthorized', 0.89, 'commercial', 2, 3000, 2021, None, 'Illegal construction near CRZ'),
        
        # Hyderabad
        ('HITEC City Tower', 'HITEC City', 'Hyderabad', 'Telangana', '500081', 17.4435, 78.3772, 'authorized', 0.97, 'commercial', 20, 180000, 2019, 'TS-HC-2019-123', 'Major tech campus'),
        ('Hussain Sagar Lake View', 'Tank Bund Road', 'Hyderabad', 'Telangana', '500004', 17.4239, 78.4738, 'unauthorized', 0.86, 'residential', 5, 12000, 2022, None, 'Construction violating lake protection zone'),
    ]
    
    cursor.executemany('''
        INSERT INTO buildings (name, address, city, state, pincode, latitude, longitude, status, confidence, building_type, floors, area_sqft, construction_year, permit_number, description)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    ''', sample_buildings)
    print("✓ Sample buildings inserted")
    
    # Sample zones
    sample_zones = [
        ('Central Delhi Residential', 'residential', None, 4, 5000, 'No commercial activities allowed'),
        ('Connaught Place Commercial', 'commercial', None, 6, 50000, 'Heritage zone restrictions apply'),
        ('Industrial Belt Okhla', 'industrial', None, 3, 100000, 'Environmental clearance required'),
        ('Yamuna Flood Plain', 'restricted', None, 0, 0, 'No construction permitted'),
    ]
    cursor.executemany('INSERT INTO zones (name, zone_type, boundary_coords, max_floors, max_area_sqft, restrictions) VALUES (?, ?, ?, ?, ?, ?)', sample_zones)
    print("✓ Sample zones inserted")
    
    # Sample reports
    sample_reports = [
        (3, 'Concerned Citizen', 'citizen@email.com', '9876543210', 'illegal_construction', 'This building appears to be constructed without proper permits in a heritage zone', 'pending', 'high'),
        (5, 'Environmental Activist', 'activist@email.com', '9876543211', 'environmental', 'Construction on Yamuna flood plain causing environmental damage', 'investigating', 'critical'),
        (10, 'Local Resident', 'resident@email.com', '9876543212', 'permit_violation', 'Additional floors added without approval', 'pending', 'medium'),
    ]
    cursor.executemany('''
        INSERT INTO reports (building_id, reporter_name, reporter_email, reporter_phone, report_type, description, status, priority)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
    ''', sample_reports)
    print("✓ Sample reports inserted")
    
    conn.commit()
    conn.close()
    
    print("\n✅ Database initialization complete!")
    print(f"Database file: database.db")
    print(f"Tables created: users, images, predictions, buildings, reports, audit_log, zones")

if __name__ == '__main__':
    init_database()
