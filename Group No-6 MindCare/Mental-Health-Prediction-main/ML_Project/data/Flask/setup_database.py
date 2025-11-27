#!/usr/bin/env python3
"""
Database Setup Script for Mental Health Prediction Application
This script creates the database and all necessary tables.
"""

import mysql.connector
from mysql.connector import Error
import hashlib
import os

def create_database():
    """Create the database if it doesn't exist"""
    try:
        # Connect to MySQL without specifying a database
        connection = mysql.connector.connect(
            host="127.0.0.1",
            user="root",
            password="12345"
        )
        
        if connection.is_connected():
            cursor = connection.cursor()
            
            # Create database
            cursor.execute("CREATE DATABASE IF NOT EXISTS mental_health_db")
            print("✅ Database 'mental_health_db' created successfully!")
            
            cursor.close()
            connection.close()
            return True
            
    except Error as e:
        print(f"❌ Error creating database: {e}")
        return False

def create_tables():
    """Create all necessary tables"""
    try:
        # Connect to the specific database
        connection = mysql.connector.connect(
            host="127.0.0.1",
            user="root",
            password="12345",
            database="mental_health_db"
        )
        
        if connection.is_connected():
            cursor = connection.cursor()
            
            # Create users table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS users (
                    id INT AUTO_INCREMENT PRIMARY KEY,
                    username VARCHAR(50) UNIQUE NOT NULL,
                    password VARCHAR(255) NOT NULL,
                    email VARCHAR(100) UNIQUE NOT NULL,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    is_active BOOLEAN DEFAULT TRUE
                )
            """)
            print("✅ Users table created successfully!")
            
            # Create user_sessions table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS user_sessions (
                    id INT AUTO_INCREMENT PRIMARY KEY,
                    user_id INT,
                    session_token VARCHAR(255) UNIQUE NOT NULL,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    expires_at TIMESTAMP,
                    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
                )
            """)
            print("✅ User sessions table created successfully!")
            
            # Create password reset tokens table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS password_reset_tokens (
                    id INT AUTO_INCREMENT PRIMARY KEY,
                    user_id INT,
                    token VARCHAR(255) UNIQUE NOT NULL,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    expires_at TIMESTAMP,
                    used BOOLEAN DEFAULT FALSE,
                    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
                )
            """)
            print("✅ Password reset tokens table created successfully!")
            
            # Create survey_responses table (for future use)
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS survey_responses (
                    id INT AUTO_INCREMENT PRIMARY KEY,
                    timestamp TIMESTAMP,
                    age INT,
                    gender VARCHAR(50),
                    country VARCHAR(100),
                    state VARCHAR(100),
                    self_employed VARCHAR(10),
                    family_history VARCHAR(10),
                    treatment VARCHAR(10),
                    work_interfere VARCHAR(50),
                    no_employees VARCHAR(50),
                    remote_work VARCHAR(10),
                    tech_company VARCHAR(10),
                    benefits VARCHAR(10),
                    care_options VARCHAR(50),
                    wellness_program VARCHAR(10),
                    seek_help VARCHAR(10),
                    anonymity VARCHAR(10),
                    leave VARCHAR(50),
                    mental_health_consequence VARCHAR(10),
                    phys_health_consequence VARCHAR(10),
                    coworkers VARCHAR(50),
                    supervisor VARCHAR(10),
                    mental_health_interview VARCHAR(10),
                    phys_health_interview VARCHAR(10),
                    mental_vs_physical VARCHAR(10),
                    obs_consequence VARCHAR(10),
                    comments TEXT,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)
            print("✅ Survey responses table created successfully!")
            
            connection.commit()
            cursor.close()
            connection.close()
            return True
            
    except Error as e:
        print(f"❌ Error creating tables: {e}")
        return False

def insert_default_users():
    """Insert default admin user"""
    try:
        connection = mysql.connector.connect(
            host="127.0.0.1",
            user="root",
            password="12345",
            database="mental_health_db"
        )
        
        if connection.is_connected():
            cursor = connection.cursor()
            
            # Check if admin user already exists
            cursor.execute("SELECT * FROM users WHERE username = 'admin'")
            if not cursor.fetchone():
                # Create admin user
                hashed_password = hashlib.sha256('admin123'.encode()).hexdigest()
                cursor.execute("""
                    INSERT INTO users (username, password, email) VALUES 
                    ('admin', %s, 'admin@mentalhealth.com')
                """, (hashed_password,))
                
                print("✅ Default admin user created successfully!")
                print("   Username: admin")
                print("   Password: admin123")
                print("   Email: admin@mentalhealth.com")
            else:
                print("ℹ️  Admin user already exists")
            
            # Check if demo user exists
            cursor.execute("SELECT * FROM users WHERE username = 'demo'")
            if not cursor.fetchone():
                # Create demo user
                hashed_password = hashlib.sha256('demo123'.encode()).hexdigest()
                cursor.execute("""
                    INSERT INTO users (username, password, email) VALUES 
                    ('demo', %s, 'demo@mentalhealth.com')
                """, (hashed_password,))
                
                print("✅ Demo user created successfully!")
                print("   Username: demo")
                print("   Password: demo123")
                print("   Email: demo@mentalhealth.com")
            else:
                print("ℹ️  Demo user already exists")
            
            connection.commit()
            cursor.close()
            connection.close()
            return True
            
    except Error as e:
        print(f"❌ Error inserting default users: {e}")
        return False

def test_connection():
    """Test database connection"""
    try:
        connection = mysql.connector.connect(
            host="127.0.0.1",
            user="root",
            password="12345",
            database="mental_health_db"
        )
        
        if connection.is_connected():
            print("✅ Database connection successful!")
            cursor = connection.cursor()
            cursor.execute("SELECT VERSION()")
            version = cursor.fetchone()
            print(f"   MySQL Version: {version[0]}")
            cursor.close()
            connection.close()
            return True
        else:
            print("❌ Database connection failed!")
            return False
            
    except Error as e:
        print(f"❌ Error testing connection: {e}")
        return False

def main():
    """Main setup function"""
    print("🧠 Mental Health Prediction - Database Setup")
    print("=" * 50)
    
    # Test connection first
    print("\n1. Testing database connection...")
    if not test_connection():
        print("\n❌ Cannot connect to MySQL. Please make sure:")
        print("   - MySQL is running")
        print("   - Username: root")
        print("   - Password: 12345")
        print("   - Host: 127.0.0.1")
        print("\nYou can modify these settings in the setup_database.py file.")
        return
    
    # Create database
    print("\n2. Creating database...")
    if not create_database():
        return
    
    # Create tables
    print("\n3. Creating tables...")
    if not create_tables():
        return
    
    # Insert default users
    print("\n4. Creating default users...")
    if not insert_default_users():
        return
    
    print("\n🎉 Database setup completed successfully!")
    print("\nYou can now run the Flask application:")
    print("   python app.py")
    print("\nDefault login credentials:")
    print("   Username: admin")
    print("   Password: admin123")

if __name__ == "__main__":
    main()
