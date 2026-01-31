# run.py - Application Entry Point

"""
Building Monitor - Online Monitoring System for Authorized/Unauthorized Buildings

This script initializes and runs the Flask application.

Usage:
    python run.py

For production:
    gunicorn -w 4 -b 0.0.0.0:5000 app:app
"""

import os
import sys

# Add the current directory to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app import app, init_db, load_model

def main():
    """Main entry point for the application"""
    
    print("=" * 60)
    print("Building Monitor - Online Monitoring System")
    print("=" * 60)
    
    # Create necessary directories
    os.makedirs('static/uploads', exist_ok=True)
    print("✓ Upload directory ready")
    
    # Initialize database
    print("Initializing database...")
    init_db()
    print("✓ Database initialized")
    
    # Load ML model
    print("Loading ML model...")
    load_model()
    print("✓ Model loaded (or placeholder active)")
    
    print("=" * 60)
    print("Starting Flask server...")
    print("Access the application at: http://localhost:5000")
    print("=" * 60)
    
    # Run the Flask application
    app.run(
        host='0.0.0.0',
        port=5000,
        debug=True
    )

if __name__ == '__main__':
    main()
