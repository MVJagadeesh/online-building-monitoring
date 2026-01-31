# seed_data.py - Seed Database with Sample Data

"""
Script to populate the database with sample building data
for testing and demonstration purposes.
"""

import sqlite3
import random
from datetime import datetime, timedelta

def get_db_connection():
    conn = sqlite3.connect('database.db')
    conn.row_factory = sqlite3.Row
    return conn

def seed_buildings():
    """Add sample buildings across major Indian cities"""
    
    buildings_data = [
        # Delhi NCR Region
        {'name': 'DLF Cyber City Tower A', 'address': 'Sector 24, Gurugram', 'city': 'Gurugram', 'state': 'Haryana', 'lat': 28.4946, 'lng': 77.0897, 'status': 'authorized', 'type': 'commercial', 'floors': 20},
        {'name': 'Illegal Farm House', 'address': 'Aravali Biodiversity Park Area', 'city': 'Gurugram', 'state': 'Haryana', 'lat': 28.4720, 'lng': 77.0520, 'status': 'unauthorized', 'type': 'residential', 'floors': 2},
        {'name': 'Noida Sector 62 IT Park', 'address': 'Block A, Sector 62', 'city': 'Noida', 'state': 'Uttar Pradesh', 'lat': 28.6274, 'lng': 77.3650, 'status': 'authorized', 'type': 'commercial', 'floors': 15},
        {'name': 'Unauthorized Factory Unit', 'address': 'Near Okhla Industrial Area', 'city': 'New Delhi', 'state': 'Delhi', 'lat': 28.5355, 'lng': 77.2750, 'status': 'unauthorized', 'type': 'industrial', 'floors': 3},
        {'name': 'Rajouri Garden Complex', 'address': 'Main Najafgarh Road', 'city': 'New Delhi', 'state': 'Delhi', 'lat': 28.6469, 'lng': 77.1228, 'status': 'authorized', 'type': 'commercial', 'floors': 8},
        {'name': 'Dwarka Sector 12 Apartments', 'address': 'Plot 45, Sector 12', 'city': 'New Delhi', 'state': 'Delhi', 'lat': 28.5921, 'lng': 77.0417, 'status': 'authorized', 'type': 'residential', 'floors': 14},
        {'name': 'Encroachment Near Metro', 'address': 'Laxmi Nagar Metro Station', 'city': 'New Delhi', 'state': 'Delhi', 'lat': 28.6304, 'lng': 77.2772, 'status': 'unauthorized', 'type': 'commercial', 'floors': 2},
        
        # Mumbai Region
        {'name': 'Oberoi Garden City', 'address': 'Goregaon East', 'city': 'Mumbai', 'state': 'Maharashtra', 'lat': 19.1663, 'lng': 72.8526, 'status': 'authorized', 'type': 'residential', 'floors': 40},
        {'name': 'Slum Redevelopment Project', 'address': 'Andheri West', 'city': 'Mumbai', 'state': 'Maharashtra', 'lat': 19.1360, 'lng': 72.8296, 'status': 'under_review', 'type': 'residential', 'floors': 12},
        {'name': 'Illegal CRZ Construction', 'address': 'Versova Beach Road', 'city': 'Mumbai', 'state': 'Maharashtra', 'lat': 19.1312, 'lng': 72.8128, 'status': 'unauthorized', 'type': 'commercial', 'floors': 4},
        {'name': 'Phoenix Mills Lower Parel', 'address': 'Senapati Bapat Marg', 'city': 'Mumbai', 'state': 'Maharashtra', 'lat': 18.9948, 'lng': 72.8268, 'status': 'authorized', 'type': 'commercial', 'floors': 6},
        {'name': 'Powai Lake Encroachment', 'address': 'Near IIT Bombay', 'city': 'Mumbai', 'state': 'Maharashtra', 'lat': 19.1285, 'lng': 72.9057, 'status': 'unauthorized', 'type': 'residential', 'floors': 3},
        
        # Bangalore Region
        {'name': 'Manyata Tech Park', 'address': 'Nagavara', 'city': 'Bangalore', 'state': 'Karnataka', 'lat': 13.0467, 'lng': 77.6217, 'status': 'authorized', 'type': 'commercial', 'floors': 18},
        {'name': 'HSR Layout Violation', 'address': 'Sector 2, HSR Layout', 'city': 'Bangalore', 'state': 'Karnataka', 'lat': 12.9121, 'lng': 77.6446, 'status': 'unauthorized', 'type': 'residential', 'floors': 5},
        {'name': 'Indiranagar Commercial Hub', 'address': '100 Feet Road', 'city': 'Bangalore', 'state': 'Karnataka', 'lat': 12.9784, 'lng': 77.6408, 'status': 'authorized', 'type': 'commercial', 'floors': 7},
        {'name': 'Bellandur Lake Violation', 'address': 'Near Bellandur Lake', 'city': 'Bangalore', 'state': 'Karnataka', 'lat': 12.9305, 'lng': 77.6701, 'status': 'unauthorized', 'type': 'residential', 'floors': 8},
        {'name': 'Marathahalli Bridge Complex', 'address': 'Outer Ring Road', 'city': 'Bangalore', 'state': 'Karnataka', 'lat': 12.9591, 'lng': 77.7010, 'status': 'authorized', 'type': 'commercial', 'floors': 12},
        
        # Chennai Region
        {'name': 'IT Expressway Tower', 'address': 'Thoraipakkam', 'city': 'Chennai', 'state': 'Tamil Nadu', 'lat': 12.9370, 'lng': 80.2333, 'status': 'authorized', 'type': 'commercial', 'floors': 16},
        {'name': 'Velachery Unauthorized Building', 'address': 'MMDA Colony', 'city': 'Chennai', 'state': 'Tamil Nadu', 'lat': 12.9815, 'lng': 80.2180, 'status': 'unauthorized', 'type': 'residential', 'floors': 4},
        {'name': 'Adyar Estuary Encroachment', 'address': 'Near Adyar River', 'city': 'Chennai', 'state': 'Tamil Nadu', 'lat': 13.0067, 'lng': 80.2565, 'status': 'unauthorized', 'type': 'residential', 'floors': 2},
        
        # Hyderabad Region
        {'name': 'Raheja Mindspace', 'address': 'Madhapur', 'city': 'Hyderabad', 'state': 'Telangana', 'lat': 17.4504, 'lng': 78.3825, 'status': 'authorized', 'type': 'commercial', 'floors': 22},
        {'name': 'Banjara Hills Excess FAR', 'address': 'Road No. 10', 'city': 'Hyderabad', 'state': 'Telangana', 'lat': 17.4156, 'lng': 78.4482, 'status': 'unauthorized', 'type': 'commercial', 'floors': 10},
        {'name': 'Gachibowli Tech Park', 'address': 'Financial District', 'city': 'Hyderabad', 'state': 'Telangana', 'lat': 17.4432, 'lng': 78.3497, 'status': 'authorized', 'type': 'commercial', 'floors': 15},
        
        # Kolkata Region
        {'name': 'Salt Lake Sector V IT Hub', 'address': 'Sector V, Bidhannagar', 'city': 'Kolkata', 'state': 'West Bengal', 'lat': 22.5766, 'lng': 88.4343, 'status': 'authorized', 'type': 'commercial', 'floors': 12},
        {'name': 'Rajarhat New Town Complex', 'address': 'Action Area II', 'city': 'Kolkata', 'state': 'West Bengal', 'lat': 22.6352, 'lng': 88.4716, 'status': 'authorized', 'type': 'residential', 'floors': 25},
        {'name': 'Hooghly Riverbank Violation', 'address': 'Near Howrah Bridge', 'city': 'Kolkata', 'state': 'West Bengal', 'lat': 22.5850, 'lng': 88.3469, 'status': 'unauthorized', 'type': 'commercial', 'floors': 3},
        
        # Pune Region
        {'name': 'Hinjewadi IT Park Phase 1', 'address': 'Rajiv Gandhi Infotech Park', 'city': 'Pune', 'state': 'Maharashtra', 'lat': 18.5912, 'lng': 73.7380, 'status': 'authorized', 'type': 'commercial', 'floors': 14},
        {'name': 'Kharadi EON IT Park', 'address': 'Kharadi', 'city': 'Pune', 'state': 'Maharashtra', 'lat': 18.5513, 'lng': 73.9422, 'status': 'authorized', 'type': 'commercial', 'floors': 16},
        {'name': 'Hill View Illegal Resort', 'address': 'Near Sinhagad Fort', 'city': 'Pune', 'state': 'Maharashtra', 'lat': 18.3660, 'lng': 73.7560, 'status': 'unauthorized', 'type': 'commercial', 'floors': 2},
    ]
    
    conn = get_db_connection()
    cursor = conn.cursor()
    
    for b in buildings_data:
        confidence = random.uniform(0.75, 0.98)
        cursor.execute('''
            INSERT OR IGNORE INTO buildings 
            (name, address, city, state, latitude, longitude, status, confidence, building_type, floors, description)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', (
            b['name'], b['address'], b.get('city', ''), b.get('state', ''),
            b['lat'], b['lng'], b['status'], confidence, b.get('type', 'mixed'),
            b.get('floors', 1), f"Building located at {b['address']}, {b.get('city', '')}"
        ))
    
    conn.commit()
    print(f"✓ Added {len(buildings_data)} sample buildings")
    conn.close()


def seed_reports():
    """Add sample reports"""
    
    conn = get_db_connection()
    cursor = conn.cursor()
    
    # Get unauthorized building IDs
    cursor.execute("SELECT id FROM buildings WHERE status = 'unauthorized'")
    unauthorized_ids = [row['id'] for row in cursor.fetchall()]
    
    report_types = ['illegal_construction', 'permit_violation', 'safety_concern', 'environmental']
    statuses = ['pending', 'investigating', 'resolved', 'dismissed']
    priorities = ['low', 'medium', 'high', 'critical']
    
    names = ['Rahul Sharma', 'Priya Patel', 'Amit Kumar', 'Sneha Gupta', 'Vijay Singh', 'Anita Desai']
    
    for i in range(15):
        building_id = random.choice(unauthorized_ids) if unauthorized_ids else None
        cursor.execute('''
            INSERT INTO reports 
            (building_id, reporter_name, reporter_email, report_type, description, status, priority)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        ''', (
            building_id,
            random.choice(names),
            f'reporter{i}@email.com',
            random.choice(report_types),
            f'Report #{i+1}: Observed potential violation that requires investigation.',
            random.choice(statuses),
            random.choice(priorities)
        ))
    
    conn.commit()
    print(f"✓ Added 15 sample reports")
    conn.close()


def seed_users():
    """Add sample users"""
    
    conn = get_db_connection()
    cursor = conn.cursor()
    
    users = [
        ('System Admin', 'admin@buildingmonitor.gov.in', 'admin'),
        ('Chief Inspector', 'inspector@buildingmonitor.gov.in', 'inspector'),
        ('Field Officer 1', 'field1@buildingmonitor.gov.in', 'officer'),
        ('Field Officer 2', 'field2@buildingmonitor.gov.in', 'officer'),
        ('Data Analyst', 'analyst@buildingmonitor.gov.in', 'analyst'),
    ]
    
    for name, email, role in users:
        cursor.execute('''
            INSERT OR IGNORE INTO users (name, email, role)
            VALUES (?, ?, ?)
        ''', (name, email, role))
    
    conn.commit()
    print(f"✓ Added {len(users)} sample users")
    conn.close()


def main():
    """Run all seed functions"""
    print("=" * 50)
    print("Seeding database with sample data...")
    print("=" * 50)
    
    seed_buildings()
    seed_reports()
    seed_users()
    
    print("=" * 50)
    print("✅ Database seeding complete!")
    print("=" * 50)


if __name__ == '__main__':
    main()
