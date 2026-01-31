# api_routes.py - Additional API Routes (Can be imported into app.py)

"""
Additional API endpoints for the Building Monitor system.
These can be imported and registered with the Flask app.
"""

from flask import Blueprint, jsonify, request
import sqlite3

api = Blueprint('api', __name__, url_prefix='/api/v1')

def get_db_connection():
    conn = sqlite3.connect('database.db')
    conn.row_factory = sqlite3.Row
    return conn


@api.route('/health')
def health_check():
    """Health check endpoint"""
    return jsonify({
        'status': 'healthy',
        'service': 'Building Monitor API',
        'version': '1.0.0'
    })


@api.route('/buildings/stats')
def building_stats():
    """Get detailed building statistics"""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    # Total by status
    cursor.execute('''
        SELECT status, COUNT(*) as count, AVG(confidence) as avg_confidence
        FROM buildings
        GROUP BY status
    ''')
    status_stats = cursor.fetchall()
    
    # Recent additions (last 30 days)
    cursor.execute('''
        SELECT COUNT(*) as count
        FROM buildings
        WHERE created_at >= datetime('now', '-30 days')
    ''')
    recent = cursor.fetchone()
    
    # By building type
    cursor.execute('''
        SELECT building_type, COUNT(*) as count
        FROM buildings
        WHERE building_type IS NOT NULL
        GROUP BY building_type
    ''')
    type_stats = cursor.fetchall()
    
    conn.close()
    
    return jsonify({
        'by_status': [dict(row) for row in status_stats],
        'recent_30_days': recent['count'],
        'by_type': [dict(row) for row in type_stats]
    })


@api.route('/buildings/nearby')
def nearby_buildings():
    """Get buildings near a specific location"""
    lat = request.args.get('lat', type=float)
    lng = request.args.get('lng', type=float)
    radius = request.args.get('radius', 0.01, type=float)
    limit = request.args.get('limit', 50, type=int)
    
    if not lat or not lng:
        return jsonify({'error': 'Latitude and longitude required'}), 400
    
    conn = get_db_connection()
    cursor = conn.cursor()
    
    cursor.execute('''
        SELECT *, 
               ABS(latitude - ?) + ABS(longitude - ?) as distance
        FROM buildings
        WHERE latitude BETWEEN ? AND ?
        AND longitude BETWEEN ? AND ?
        ORDER BY distance
        LIMIT ?
    ''', (lat, lng, lat - radius, lat + radius, lng - radius, lng + radius, limit))
    
    buildings = cursor.fetchall()
    conn.close()
    
    return jsonify([dict(row) for row in buildings])


@api.route('/buildings/cluster')
def building_clusters():
    """Get building clusters for map visualization"""
    zoom = request.args.get('zoom', 10, type=int)
    
    conn = get_db_connection()
    cursor = conn.cursor()
    
    # Simplified clustering based on rounded coordinates
    precision = max(1, 4 - zoom // 4)
    
    cursor.execute(f'''
        SELECT 
            ROUND(latitude, {precision}) as cluster_lat,
            ROUND(longitude, {precision}) as cluster_lng,
            COUNT(*) as count,
            SUM(CASE WHEN status = 'authorized' THEN 1 ELSE 0 END) as authorized,
            SUM(CASE WHEN status = 'unauthorized' THEN 1 ELSE 0 END) as unauthorized
        FROM buildings
        GROUP BY cluster_lat, cluster_lng
    ''')
    
    clusters = cursor.fetchall()
    conn.close()
    
    return jsonify([dict(row) for row in clusters])


@api.route('/reports/summary')
def reports_summary():
    """Get reports summary"""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    # By status
    cursor.execute('''
        SELECT status, COUNT(*) as count
        FROM reports
        GROUP BY status
    ''')
    by_status = cursor.fetchall()
    
    # By type
    cursor.execute('''
        SELECT report_type, COUNT(*) as count
        FROM reports
        GROUP BY report_type
    ''')
    by_type = cursor.fetchall()
    
    # Recent (last 7 days)
    cursor.execute('''
        SELECT COUNT(*) as count
        FROM reports
        WHERE created_at >= datetime('now', '-7 days')
    ''')
    recent = cursor.fetchone()
    
    conn.close()
    
    return jsonify({
        'by_status': [dict(row) for row in by_status],
        'by_type': [dict(row) for row in by_type],
        'recent_7_days': recent['count']
    })


@api.route('/zones')
def get_zones():
    """Get all defined zones"""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    cursor.execute('SELECT * FROM zones')
    zones = cursor.fetchall()
    conn.close()
    
    return jsonify([dict(row) for row in zones])


@api.route('/export/buildings')
def export_buildings():
    """Export building data as JSON"""
    status_filter = request.args.get('status')
    
    conn = get_db_connection()
    cursor = conn.cursor()
    
    if status_filter:
        cursor.execute('SELECT * FROM buildings WHERE status = ?', (status_filter,))
    else:
        cursor.execute('SELECT * FROM buildings')
    
    buildings = cursor.fetchall()
    conn.close()
    
    return jsonify({
        'export_date': datetime.now().isoformat(),
        'total_records': len(buildings),
        'data': [dict(row) for row in buildings]
    })


# To use these routes, add to app.py:
# from api_routes import api
# app.register_blueprint(api)


from datetime import datetime
