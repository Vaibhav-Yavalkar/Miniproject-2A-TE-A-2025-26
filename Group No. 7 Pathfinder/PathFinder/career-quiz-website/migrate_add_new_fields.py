#!/usr/bin/env python3
"""
Migration script to add new profile fields to users table
Run this script after updating the models.py file
"""

from flask import Flask
from models import db, User
from config import config
import os

# Create Flask app
app = Flask(__name__)

# Load configuration
config_name = os.environ.get('FLASK_ENV', 'development')
app.config.from_object(config[config_name])

# Initialize database
db.init_app(app)

def migrate_new_fields():
    """Add new profile fields to existing database"""
    with app.app_context():
        new_columns = [
            ('stream', 'VARCHAR(100)'),
            ('affordability', 'VARCHAR(50)'),
            ('salary_expectation', 'VARCHAR(50)'),
            ('job_sector', 'VARCHAR(50)'),
            ('personality', 'VARCHAR(50)'),
            ('work_style', 'VARCHAR(50)')
        ]
        
        for column_name, column_type in new_columns:
            try:
                with db.engine.connect() as conn:
                    conn.execute(db.text(f'ALTER TABLE users ADD COLUMN {column_name} {column_type}'))
                    conn.commit()
                print(f"[OK] Added {column_name} column to users table")
            except Exception as e:
                if "duplicate column name" in str(e).lower() or "already exists" in str(e).lower():
                    print(f"[INFO] {column_name} column already exists")
                else:
                    print(f"[WARNING] Error adding {column_name} column: {e}")

if __name__ == '__main__':
    migrate_new_fields()
