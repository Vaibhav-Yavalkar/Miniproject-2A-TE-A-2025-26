from flask import Flask, render_template, request, redirect, url_for, session, flash
import pickle
import joblib
import os
import pandas as pd
import mysql.connector
from mysql.connector import Error
import hashlib
import secrets
from datetime import datetime, timedelta
from config import Config
import json
import random

app = Flask(__name__, template_folder='templates')
app.config.from_object(Config)

# Resolve paths relative to this file so it works regardless of CWD
current_dir = os.path.dirname(os.path.abspath(__file__))
model_path = os.path.join(current_dir, "model.pkl")
feature_values_path = os.path.join(current_dir, "feature_values.pkl")

# Database connection function
def get_db_connection():
    try:
        connection = mysql.connector.connect(
            host="127.0.0.1",
            user="root",
            password="12345",
            database="mental_health_db"
        )
        return connection
    except Error as e:
        print(f"Error connecting to MySQL: {e}")
        return None

# Initialize database tables
def init_database():
    connection = get_db_connection()
    if connection:
        try:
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
            
            # Create progress tracking table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS user_progress (
                    id INT AUTO_INCREMENT PRIMARY KEY,
                    user_id INT,
                    mood VARCHAR(50) NOT NULL,
                    stress_level INT NOT NULL,
                    notes TEXT,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
                )
            """)
            
            # Create assessment history table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS assessment_history (
                    id INT AUTO_INCREMENT PRIMARY KEY,
                    user_id INT,
                    prediction_result VARCHAR(100) NOT NULL,
                    assessment_data JSON,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
                )
            """)
            
            # Insert default admin user if not exists
            cursor.execute("SELECT * FROM users WHERE username = 'admin'")
            if not cursor.fetchone():
                hashed_password = hashlib.sha256('admin123'.encode()).hexdigest()
                cursor.execute("""
                    INSERT INTO users (username, password, email) VALUES 
                    ('admin', %s, 'admin@mentalhealth.com')
                """, (hashed_password,))
            
            connection.commit()
            cursor.close()
            connection.close()
            print("Database initialized successfully!")
            
        except Error as e:
            print(f"Error initializing database: {e}")

# Load ML model
try:
    model = pickle.load(open(model_path, "rb"))
    ct = joblib.load(feature_values_path)
    print("ML model loaded successfully!")
except Exception as e:
    print(f"Error loading ML model: {e}")
    model = None
    ct = None

# Authentication decorator
def login_required(f):
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    decorated_function.__name__ = f.__name__
    return decorated_function

# Personalized Suggestions Engine
def generate_personalized_suggestions(user_id):
    """Generate personalized suggestions based on user's assessment history and progress"""
    
    suggestions = []
    connection = get_db_connection()
    
    if not connection:
        return []
    
    try:
        cursor = connection.cursor(dictionary=True)
        
        # Get user's latest assessment data
        cursor.execute("""
            SELECT assessment_data, prediction_result, created_at 
            FROM assessment_history 
            WHERE user_id = %s 
            ORDER BY created_at DESC 
            LIMIT 1
        """, (user_id,))
        latest_assessment = cursor.fetchone()
        
        # Get user's progress data
        cursor.execute("""
            SELECT mood, stress_level, created_at 
            FROM user_progress 
            WHERE user_id = %s 
            ORDER BY created_at DESC 
            LIMIT 10
        """, (user_id,))
        progress_data = cursor.fetchall()
        
        # Base suggestions for all users
        base_suggestions = [
            {
                'type': 'wellness',
                'title': 'Daily Mindfulness Practice',
                'description': 'Start with 5-10 minutes of daily meditation or mindfulness exercises. Apps like Headspace or Calm can guide you through beginner-friendly sessions.',
                'priority': 0.7
            },
            {
                'type': 'lifestyle',
                'title': 'Regular Sleep Schedule',
                'description': 'Maintain a consistent sleep schedule by going to bed and waking up at the same time daily. Aim for 7-9 hours of quality sleep.',
                'priority': 0.8
            },
            {
                'type': 'physical',
                'title': 'Physical Exercise Routine',
                'description': 'Engage in at least 30 minutes of physical activity 3-4 times per week. This could be walking, jogging, yoga, or any activity you enjoy.',
                'priority': 0.6
            }
        ]
        
        # Analyze assessment data for personalized suggestions
        if latest_assessment and latest_assessment['assessment_data']:
            try:
                assessment_data = json.loads(latest_assessment['assessment_data'])
                
                # High-risk suggestions
                if 'requires' in latest_assessment['prediction_result']:
                    base_suggestions.extend([
                        {
                            'type': 'professional',
                            'title': 'Consider Professional Support',
                            'description': 'Based on your assessment, it may be beneficial to speak with a mental health professional. Consider scheduling an appointment with a therapist or counselor.',
                            'priority': 1.0
                        },
                        {
                            'type': 'crisis',
                            'title': 'Crisis Resources Available',
                            'description': 'If you\'re experiencing thoughts of self-harm, please reach out immediately. National Suicide Prevention Lifeline: 988 or text HOME to 741741.',
                            'priority': 1.0
                        }
                    ])
                
                # Work-related suggestions
                if assessment_data.get('work_interfere') in ['Often', 'Sometimes']:
                    base_suggestions.append({
                        'type': 'workplace',
                        'title': 'Workplace Mental Health Resources',
                        'description': 'Explore your company\'s Employee Assistance Program (EAP) or speak with HR about mental health accommodations and resources.',
                        'priority': 0.9
                    })
                    base_suggestions.append({
                        'type': 'workplace',
                        'title': 'Structure Your Workday With Recovery Breaks',
                        'description': 'Use the Pomodoro technique (25/5) and block focus time. Schedule short walks and screen breaks to reduce cognitive load and prevent burnout.',
                        'priority': 0.75
                    })
                
                # Family history considerations
                if assessment_data.get('family_history') == 'Yes':
                    base_suggestions.append({
                        'type': 'prevention',
                        'title': 'Preventive Mental Health Care',
                        'description': 'Given your family history, consider regular mental health check-ups and learn about early warning signs to watch for.',
                        'priority': 0.8
                    })
                
                # Social support suggestions
                if assessment_data.get('coworkers') in ['No', 'Some of them'] or assessment_data.get('supervisor') in ['No', 'Some of them']:
                    base_suggestions.append({
                        'type': 'social',
                        'title': 'Build Support Networks',
                        'description': 'Consider joining support groups, online communities, or social activities to build stronger connections and reduce isolation.',
                        'priority': 0.7
                    })
                    base_suggestions.append({
                        'type': 'social',
                        'title': 'Identify a Trusted Ally at Work',
                        'description': 'Pick one trusted colleague or mentor to check in with weekly. A single strong tie at work can substantially buffer stress.',
                        'priority': 0.65
                    })
                
                # Benefits and care options
                if assessment_data.get('benefits') == 'No' or assessment_data.get('care_options') == 'No':
                    base_suggestions.append({
                        'type': 'resources',
                        'title': 'Explore Mental Health Resources',
                        'description': 'Look into community mental health centers, sliding-scale therapy options, or online therapy platforms that may be more accessible.',
                        'priority': 0.8
                    })
                    base_suggestions.append({
                        'type': 'resources',
                        'title': 'Low-Cost and Online Therapy Platforms',
                        'description': 'Compare options like OpenPath Collective, 7 Cups, or local university clinics. Many offer affordable or free counseling.',
                        'priority': 0.7
                    })

                # Age-specific guidance
                age_value = assessment_data.get('age') or assessment_data.get('Age')
                try:
                    age_num = float(age_value) if age_value is not None else None
                except Exception:
                    age_num = None
                if age_num is not None and age_num < 25:
                    base_suggestions.append({
                        'type': 'education',
                        'title': 'Campus or Youth Counseling Services',
                        'description': 'If you\'re in school or early career, check campus counseling, youth helplines, or mentorship programs tailored to young adults.',
                        'priority': 0.75
                    })
                    base_suggestions.append({
                        'type': 'lifestyle',
                        'title': 'Study-Life Balance Routine',
                        'description': 'Plan weekly routines with classes/work, exercise, and social time. Protect 8 hours of sleep for memory, mood, and performance.',
                        'priority': 0.65
                    })
                if age_num is not None and age_num >= 50:
                    base_suggestions.append({
                        'type': 'wellness',
                        'title': 'Gentle Activity and Social Groups',
                        'description': 'Consider walking groups, tai chi, or community centers. Light daily movement and social contact support mood and cognition.',
                        'priority': 0.7
                    })

                # Remote work ergonomics and routines
                if assessment_data.get('remote_work') == 'Yes':
                    base_suggestions.append({
                        'type': 'workplace',
                        'title': 'Remote Work Ergonomics and Boundaries',
                        'description': 'Optimize your desk setup, set start/stop times, and create a shutdown ritual. Keep work out of sleep spaces to protect rest.',
                        'priority': 0.7
                    })

                # Self-employed structure
                if assessment_data.get('self_employed') == 'Yes':
                    base_suggestions.append({
                        'type': 'workplace',
                        'title': 'Design Weekly Structure and Accountability',
                        'description': 'Define weekly objectives, use time blocking, and set accountability check-ins to reduce uncertainty and improve focus.',
                        'priority': 0.7
                    })

                # Interview/leave policy stigma
                if assessment_data.get('mental_health_interview') in ['No', 'Maybe'] or assessment_data.get('anonymity') == 'No':
                    base_suggestions.append({
                        'type': 'education',
                        'title': 'Know Your Rights and Stigma-Reduction Resources',
                        'description': 'Review local labor protections, your HR handbook, and reputable anti-stigma resources. Plan safe disclosure only if beneficial.',
                        'priority': 0.7
                    })
                if assessment_data.get('leave') in ['Somewhat difficult', 'Very difficult']:
                    base_suggestions.append({
                        'type': 'resources',
                        'title': 'Plan for Health Leave Options',
                        'description': 'Document symptoms and needs, talk to HR/primary care, and explore flexible arrangements or protected leave where applicable.',
                        'priority': 0.75
                    })

                # Health parity education
                if assessment_data.get('phys_health_consequence') in ['Yes'] and assessment_data.get('mental_vs_physical') in ['No']:
                    base_suggestions.append({
                        'type': 'education',
                        'title': 'Mental-Physical Health Parity',
                        'description': 'Learn how mental and physical health interact. Treat mental health care as essential—early support prevents escalation.',
                        'priority': 0.65
                    })
                
            except json.JSONDecodeError:
                pass
        
        # Analyze progress trends
        if progress_data:
            recent_stress_levels = [p['stress_level'] for p in progress_data[:5]]
            avg_stress = sum(recent_stress_levels) / len(recent_stress_levels) if recent_stress_levels else 5
            
            if avg_stress >= 7:
                base_suggestions.append({
                    'type': 'stress',
                    'title': 'Stress Management Techniques',
                    'description': 'Your recent stress levels appear elevated. Try deep breathing exercises, progressive muscle relaxation, or consider stress management workshops.',
                    'priority': 0.9
                })
            
            # Check for mood patterns
            recent_moods = [p['mood'] for p in progress_data[:5]]
            negative_moods = ['sad', 'anxious', 'stressed', 'overwhelmed']
            if any(mood in negative_moods for mood in recent_moods):
                base_suggestions.append({
                    'type': 'mood',
                    'title': 'Mood Tracking and Awareness',
                    'description': 'Continue tracking your mood patterns. Consider identifying triggers and developing coping strategies for difficult emotions.',
                    'priority': 0.7
                })
        
        # Add educational and lifestyle suggestions
        educational_suggestions = [
            {
                'type': 'education',
                'title': 'Mental Health Education',
                'description': 'Learn more about mental health through reputable sources like NAMI, Mental Health America, or psychology today articles.',
                'priority': 0.5
            },
            {
                'type': 'nutrition',
                'title': 'Nutrition and Mental Health',
                'description': 'Focus on a balanced diet rich in omega-3 fatty acids, whole grains, and fresh fruits and vegetables. Limit caffeine and alcohol.',
                'priority': 0.6
            },
            {
                'type': 'social',
                'title': 'Social Connection',
                'description': 'Schedule regular social activities with friends and family. Social connections are crucial for mental well-being.',
                'priority': 0.6
            },
            {
                'type': 'hobby',
                'title': 'Engage in Hobbies',
                'description': 'Dedicate time to activities you enjoy. Creative hobbies like art, music, or writing can be particularly therapeutic.',
                'priority': 0.5
            }
        ]
        
        # Randomly select some educational suggestions (shuffle for variety)
        random.shuffle(educational_suggestions)
        base_suggestions.extend(educational_suggestions[:3])
        
        # De-duplicate by title to avoid repeats and then sort by priority
        seen_titles = set()
        unique_suggestions = []
        for s in base_suggestions:
            title_key = s.get('title', '').strip().lower()
            if title_key and title_key not in seen_titles:
                seen_titles.add(title_key)
                unique_suggestions.append(s)

        unique_suggestions.sort(key=lambda x: x['priority'], reverse=True)
        top_suggestions = unique_suggestions[:8]  # Limit to 8 suggestions
        
        # Save suggestions to database
        cursor.execute("DELETE FROM personalized_suggestions WHERE user_id = %s", (user_id,))
        
        for suggestion in top_suggestions:
            cursor.execute("""
                INSERT INTO personalized_suggestions 
                (user_id, suggestion_type, title, description, priority_score) 
                VALUES (%s, %s, %s, %s, %s)
            """, (user_id, suggestion['type'], suggestion['title'], 
                  suggestion['description'], suggestion['priority']))
        
        connection.commit()
        suggestions = top_suggestions
        
    except Exception as e:
        print(f"Error generating suggestions: {e}")
    finally:
        cursor.close()
        connection.close()
    
    return suggestions
def import_survey_data():
    try:
        # Read the CSV file
        df = pd.read_csv('mental_health.csv')
        
        # Clean the data
        df = df.replace({'\r': '', '\n': ' '}, regex=True)  # Clean line breaks
        df = df.where(pd.notnull(df), None)  # Replace NaN with None
        
        connection = get_db_connection()
        if connection:
            cursor = connection.cursor()
            
            # Insert data into the database
            for _, row in df.iterrows():
                # Handle the age column (some values are invalid like -29, 99999999999)
                try:
                    age = int(row['Age']) if pd.notnull(row['Age']) and str(row['Age']).isdigit() and 0 < int(row['Age']) < 120 else None
                except:
                    age = None
                
                cursor.execute("""
                    INSERT INTO survey_responses (
                        timestamp, age, gender, country, state, self_employed, 
                        family_history, treatment, work_interfere, no_employees, 
                        remote_work, tech_company, benefits, care_options, 
                        wellness_program, seek_help, anonymity, leave, 
                        mental_health_consequence, phys_health_consequence, 
                        coworkers, supervisor, mental_health_interview, 
                        phys_health_interview, mental_vs_physical, obs_consequence, comments
                    ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
                """, (
                    row['Timestamp'] if 'Timestamp' in row and pd.notnull(row['Timestamp']) else None,
                    age,
                    row['Gender'] if 'Gender' in row and pd.notnull(row['Gender']) else None,
                    row['Country'] if 'Country' in row and pd.notnull(row['Country']) else None,
                    row['state'] if 'state' in row and pd.notnull(row['state']) else None,
                    row['self_employed'] if 'self_employed' in row and pd.notnull(row['self_employed']) else None,
                    row['family_history'] if 'family_history' in row and pd.notnull(row['family_history']) else None,
                    row['treatment'] if 'treatment' in row and pd.notnull(row['treatment']) else None,
                    row['work_interfere'] if 'work_interfere' in row and pd.notnull(row['work_interfere']) else None,
                    row['no_employees'] if 'no_employees' in row and pd.notnull(row['no_employees']) else None,
                    row['remote_work'] if 'remote_work' in row and pd.notnull(row['remote_work']) else None,
                    row['tech_company'] if 'tech_company' in row and pd.notnull(row['tech_company']) else None,
                    row['benefits'] if 'benefits' in row and pd.notnull(row['benefits']) else None,
                    row['care_options'] if 'care_options' in row and pd.notnull(row['care_options']) else None,
                    row['wellness_program'] if 'wellness_program' in row and pd.notnull(row['wellness_program']) else None,
                    row['seek_help'] if 'seek_help' in row and pd.notnull(row['seek_help']) else None,
                    row['anonymity'] if 'anonymity' in row and pd.notnull(row['anonymity']) else None,
                    row['leave'] if 'leave' in row and pd.notnull(row['leave']) else None,
                    row['mental_health_consequence'] if 'mental_health_consequence' in row and pd.notnull(row['mental_health_consequence']) else None,
                    row['phys_health_consequence'] if 'phys_health_consequence' in row and pd.notnull(row['phys_health_consequence']) else None,
                    row['coworkers'] if 'coworkers' in row and pd.notnull(row['coworkers']) else None,
                    row['supervisor'] if 'supervisor' in row and pd.notnull(row['supervisor']) else None,
                    row['mental_health_interview'] if 'mental_health_interview' in row and pd.notnull(row['mental_health_interview']) else None,
                    row['phys_health_interview'] if 'phys_health_interview' in row and pd.notnull(row['phys_health_interview']) else None,
                    row['mental_vs_physical'] if 'mental_vs_physical' in row and pd.notnull(row['mental_vs_physical']) else None,
                    row['obs_consequence'] if 'obs_consequence' in row and pd.notnull(row['obs_consequence']) else None,
                    row['comments'] if 'comments' in row and pd.notnull(row['comments']) else None
                ))
            
            connection.commit()
            cursor.close()
            connection.close()
            print("Survey data imported successfully!")
            
    except Exception as e:
        print(f"Error importing survey data: {e}")
# Routes
@app.route('/')
def logo():
    return render_template("logo.html")

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        
        # Hash the password
        hashed_password = hashlib.sha256(password.encode()).hexdigest()
        
        connection = get_db_connection()
        if connection:
            try:
                cursor = connection.cursor(dictionary=True)
                cursor.execute("SELECT * FROM users WHERE username = %s AND password = %s AND is_active = TRUE", 
                             (username, hashed_password))
                user = cursor.fetchone()
                
                if user:
                    # Create session
                    session_token = secrets.token_urlsafe(32)
                    expires_at = datetime.now() + timedelta(hours=24)
                    
                    cursor.execute("""
                        INSERT INTO user_sessions (user_id, session_token, expires_at) 
                        VALUES (%s, %s, %s)
                    """, (user['id'], session_token, expires_at))
                    
                    connection.commit()
                    
                    session['user_id'] = user['id']
                    session['username'] = user['username']
                    session['session_token'] = session_token
                    
                    return redirect(url_for('home'))
                else:
                    return render_template("login.html", message="Invalid username or password")
                    
            except Error as e:
                print(f"Database error: {e}")
                return render_template("login.html", message="Database error occurred")
            finally:
                cursor.close()
                connection.close()
        else:
            return render_template("login.html", message="Database connection failed")
    
    return render_template("login.html")

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form['username']
        email = request.form['email']
        password = request.form['password']
        confirm_password = request.form['confirm_password']
        
        if password != confirm_password:
            return render_template("register.html", message="Passwords do not match")
        
        if len(password) < 6:
            return render_template("register.html", message="Password must be at least 6 characters")
        
        # Hash the password
        hashed_password = hashlib.sha256(password.encode()).hexdigest()
        
        connection = get_db_connection()
        if connection:
            try:
                cursor = connection.cursor()
                
                # Check if username already exists
                cursor.execute("SELECT * FROM users WHERE username = %s", (username,))
                if cursor.fetchone():
                    return render_template("register.html", message="Username already exists")
                
                # Check if email already exists
                cursor.execute("SELECT * FROM users WHERE email = %s", (email,))
                if cursor.fetchone():
                    return render_template("register.html", message="Email already exists")
                
                # Insert new user
                cursor.execute("""
                    INSERT INTO users (username, password, email) 
                    VALUES (%s, %s, %s)
                """, (username, hashed_password, email))
                
                connection.commit()
                return render_template("login.html", message="Registration successful! Please login.")
                
            except Error as e:
                print(f"Database error: {e}")
                return render_template("register.html", message="Database error occurred")
            finally:
                cursor.close()
                connection.close()
        else:
            return render_template("register.html", message="Database connection failed")
    
    return render_template("register.html")

@app.route('/logout')
def logout():
    if 'session_token' in session:
        connection = get_db_connection()
        if connection:
            try:
                cursor = connection.cursor()
                cursor.execute("DELETE FROM user_sessions WHERE session_token = %s", (session['session_token'],))
                connection.commit()
            except Error as e:
                print(f"Error logging out: {e}")
            finally:
                cursor.close()
                connection.close()
    
    session.clear()
    return redirect(url_for('logo'))

@app.route('/home')
@login_required
def home():
    return render_template("home.html")

@app.route('/pred')
@login_required
def pred():
    return render_template("index.html")

@app.route('/out', methods=["POST"])
@login_required
def output():
    if not model or not ct:
        return "❌ Error: ML model not loaded"
    
    try:
        # ✅ Get and validate age
        age_value = request.form["age"]
        try:
            age = float(age_value)
        except ValueError:
            return f"❌ Error: Invalid age value '{age_value}'"

        # ✅ Extract form inputs (without 'leave')
        data = [[
            age,
            request.form["gender"],
            request.form["self_employed"],
            request.form["family_history"],
            request.form["work_interfere"],
            request.form["no_employees"],
            request.form["remote_work"],
            request.form["tech_company"],
            request.form["benefits"],
            request.form["care_options"],
            request.form["wellness_program"],
            request.form["seek_help"],
            request.form["anonymity"],
            request.form["mental_health_consequence"],
            request.form["phys_health_consequence"],
            request.form["coworkers"],
            request.form["supervisor"],
            request.form["mental_health_interview"],
            request.form["phys_health_interview"],
            request.form["mental_vs_physical"],
            request.form["obs_consequence"]
        ]]

        # ✅ Column names — ensure matches what model expects
        feature_cols = [
            'Age', 'Gender', 'self_employed', 'family_history', 'work_interfere',
            'no_employees', 'remote_work', 'tech_company', 'benefits', 'care_options',
            'wellness_program', 'seek_help', 'anonymity',
            'mental_health_consequence', 'phys_health_consequence', 'coworkers',
            'supervisor', 'mental_health_interview', 'phys_health_interview',
            'mental_vs_physical', 'obs_consequence'
        ]

        # ✅ Convert to DataFrame
        df = pd.DataFrame(data, columns=feature_cols)

        # ✅ Transform and predict
        transformed = ct.transform(df)
        prediction = model.predict(transformed)[0]

        result = "requires" if prediction == 1 else "doesn't require"
        result_text = f"This person {result} mental health treatment."
        
        # Save assessment to history
        connection = get_db_connection()
        if connection:
            try:
                cursor = connection.cursor()
                assessment_data = {
                    'age': age,
                    'gender': request.form["gender"],
                    'self_employed': request.form["self_employed"],
                    'family_history': request.form["family_history"],
                    'work_interfere': request.form["work_interfere"],
                    'no_employees': request.form["no_employees"],
                    'remote_work': request.form["remote_work"],
                    'tech_company': request.form["tech_company"],
                    'benefits': request.form["benefits"],
                    'care_options': request.form["care_options"],
                    'wellness_program': request.form["wellness_program"],
                    'seek_help': request.form["seek_help"],
                    'anonymity': request.form["anonymity"],
                    'mental_health_consequence': request.form["mental_health_consequence"],
                    'phys_health_consequence': request.form["phys_health_consequence"],
                    'coworkers': request.form["coworkers"],
                    'supervisor': request.form["supervisor"],
                    'mental_health_interview': request.form["mental_health_interview"],
                    'phys_health_interview': request.form["phys_health_interview"],
                    'mental_vs_physical': request.form["mental_vs_physical"],
                    'obs_consequence': request.form["obs_consequence"]
                }
                
                cursor.execute("""
                    INSERT INTO assessment_history (user_id, prediction_result, assessment_data) 
                    VALUES (%s, %s, %s)
                """, (session['user_id'], result_text, json.dumps(assessment_data)))
                
                connection.commit()
                cursor.close()
                connection.close()
                
                # Generate personalized suggestions based on the new assessment
                try:
                    generate_personalized_suggestions(session['user_id'])
                except Exception as e:
                    print(f"Error generating suggestions after assessment: {e}")
                    
            except Exception as e:
                print(f"Error saving assessment history: {e}")
        
        return render_template("output.html", y=result_text)

    except Exception as e:
        return f"❌ Error: {str(e)}"

@app.route('/forgot_password', methods=['GET', 'POST'])
def forgot_password():
    if request.method == 'POST':
        email = request.form['email']
        
        connection = get_db_connection()
        if connection:
            try:
                cursor = connection.cursor(dictionary=True)
                cursor.execute("SELECT * FROM users WHERE email = %s AND is_active = TRUE", (email,))
                user = cursor.fetchone()
                
                if user:
                    # Generate reset token
                    reset_token = secrets.token_urlsafe(32)
                    expires_at = datetime.now() + timedelta(hours=1)  # Token expires in 1 hour
                    
                    # Store reset token in database
                    cursor.execute("""
                        INSERT INTO password_reset_tokens (user_id, token, expires_at) 
                        VALUES (%s, %s, %s)
                    """, (user['id'], reset_token, expires_at))
                    
                    connection.commit()
                    
                    # In a real application, you would send an email here
                    # For now, we'll just show the token in the response
                    reset_url = url_for('reset_password', token=reset_token, _external=True)
                    
                    return render_template("forgot_password.html", 
                                         message=f"Password reset link sent to {email}. For demo purposes, click here: {reset_url}")
                else:
                    return render_template("forgot_password.html", message="Email not found")
                    
            except Error as e:
                print(f"Database error: {e}")
                return render_template("forgot_password.html", message="Database error occurred")
            finally:
                cursor.close()
                connection.close()
        else:
            return render_template("forgot_password.html", message="Database connection failed")
    
    return render_template("forgot_password.html")

@app.route('/reset_password/<token>', methods=['GET', 'POST'])
def reset_password(token):
    if request.method == 'POST':
        new_password = request.form['new_password']
        confirm_password = request.form['confirm_password']
        
        if new_password != confirm_password:
            return render_template("reset_password.html", token=token, message="Passwords do not match")
        
        if len(new_password) < 6:
            return render_template("reset_password.html", token=token, message="Password must be at least 6 characters")
        
        connection = get_db_connection()
        if connection:
            try:
                cursor = connection.cursor(dictionary=True)
                
                # Check if token is valid and not expired
                cursor.execute("""
                    SELECT prt.*, u.email 
                    FROM password_reset_tokens prt 
                    JOIN users u ON prt.user_id = u.id 
                    WHERE prt.token = %s AND prt.expires_at > NOW() AND prt.used = FALSE
                """, (token,))
                
                reset_record = cursor.fetchone()
                
                if reset_record:
                    # Update password
                    hashed_password = hashlib.sha256(new_password.encode()).hexdigest()
                    cursor.execute("UPDATE users SET password = %s WHERE id = %s", 
                                 (hashed_password, reset_record['user_id']))
                    
                    # Mark token as used
                    cursor.execute("UPDATE password_reset_tokens SET used = TRUE WHERE token = %s", (token,))
                    
                    connection.commit()
                    return render_template("login.html", message="Password reset successful! Please login with your new password.")
                else:
                    return render_template("reset_password.html", token=token, message="Invalid or expired reset token")
                    
            except Error as e:
                print(f"Database error: {e}")
                return render_template("reset_password.html", token=token, message="Database error occurred")
            finally:
                cursor.close()
                connection.close()
        else:
            return render_template("reset_password.html", token=token, message="Database connection failed")
    
    return render_template("reset_password.html", token=token)

@app.route('/save_progress', methods=['POST'])
@login_required
def save_progress():
    mood = request.form['mood']
    stress_level = request.form['stress_level']
    notes = request.form.get('notes', '')
    
    connection = get_db_connection()
    if connection:
        try:
            cursor = connection.cursor()
            cursor.execute("""
                INSERT INTO user_progress (user_id, mood, stress_level, notes) 
                VALUES (%s, %s, %s, %s)
            """, (session['user_id'], mood, stress_level, notes))
            
            connection.commit()
            cursor.close()
            connection.close()
            
            flash('Progress saved successfully!', 'success')
            return redirect(url_for('progress_dashboard'))
            
        except Error as e:
            print(f"Database error: {e}")
            flash('Error saving progress', 'error')
            return redirect(url_for('home'))
    else:
        flash('Database connection failed', 'error')
        return redirect(url_for('home'))

@app.route('/progress_dashboard')
@login_required
def progress_dashboard():
    connection = get_db_connection()
    if connection:
        try:
            cursor = connection.cursor(dictionary=True)
            
            # Get user's progress data
            cursor.execute("""
                SELECT mood, stress_level, notes, created_at 
                FROM user_progress 
                WHERE user_id = %s 
                ORDER BY created_at DESC 
                LIMIT 30
            """, (session['user_id'],))
            progress_data = cursor.fetchall()
            
            # Get assessment history
            cursor.execute("""
                SELECT prediction_result, created_at 
                FROM assessment_history 
                WHERE user_id = %s 
                ORDER BY created_at DESC 
                LIMIT 10
            """, (session['user_id'],))
            assessment_history = cursor.fetchall()
            
            cursor.close()
            connection.close()
            
            return render_template("progress_dashboard.html", 
                                 progress_data=progress_data, 
                                 assessment_history=assessment_history)
            
        except Error as e:
            print(f"Database error: {e}")
            return render_template("progress_dashboard.html", 
                                 progress_data=[], 
                                 assessment_history=[])
    else:
        return render_template("progress_dashboard.html", 
                             progress_data=[], 
                             assessment_history=[])

@app.route('/export_progress')
@login_required
def export_progress():
    connection = get_db_connection()
    if connection:
        try:
            cursor = connection.cursor(dictionary=True)
            
            # Get all user's progress data
            cursor.execute("""
                SELECT mood, stress_level, notes, created_at 
                FROM user_progress 
                WHERE user_id = %s 
                ORDER BY created_at DESC
            """, (session['user_id'],))
            progress_data = cursor.fetchall()
            
            cursor.close()
            connection.close()
            
            # Create CSV data
            import csv
            from io import StringIO
            
            output = StringIO()
            writer = csv.writer(output)
            writer.writerow(['Date', 'Mood', 'Stress Level', 'Notes'])
            
            for row in progress_data:
                writer.writerow([
                    row['created_at'].strftime('%Y-%m-%d %H:%M:%S'),
                    row['mood'],
                    row['stress_level'],
                    row['notes'] or ''
                ])
            
            from flask import Response
            output.seek(0)
            return Response(
                output.getvalue(),
                mimetype='text/csv',
                headers={'Content-Disposition': 'attachment; filename=mental_health_progress.csv'}
            )
            
        except Error as e:
            print(f"Database error: {e}")
            flash('Error exporting data', 'error')
            return redirect(url_for('progress_dashboard'))
    else:
        flash('Database connection failed', 'error')
        return redirect(url_for('progress_dashboard'))

@app.route('/resources')
@login_required
def resources():
    return render_template("resources.html")

@app.route('/community')
@login_required
def community():
    return render_template("community.html")

@app.route('/personalized_suggestions')
@login_required
def personalized_suggestions():
    """Display personalized suggestions for the user"""
    try:
        # Generate fresh suggestions
        suggestions = generate_personalized_suggestions(session['user_id'])
        
        # Also get stored suggestions from database
        connection = get_db_connection()
        stored_suggestions = []
        
        if connection:
            try:
                cursor = connection.cursor(dictionary=True)
                cursor.execute("""
                    SELECT * FROM personalized_suggestions 
                    WHERE user_id = %s 
                    ORDER BY priority_score DESC, created_at DESC
                """, (session['user_id'],))
                stored_suggestions = cursor.fetchall()
                cursor.close()
                connection.close()
            except Exception as e:
                print(f"Error fetching stored suggestions: {e}")
        
        # Use stored suggestions if available, otherwise use generated ones
        final_suggestions = stored_suggestions if stored_suggestions else suggestions
        
        return render_template("personalized_suggestions.html", 
                             suggestions=final_suggestions,
                             username=session.get('username', 'User'))
        
    except Exception as e:
        print(f"Error in personalized_suggestions route: {e}")
        return render_template("personalized_suggestions.html", 
                             suggestions=[],
                             username=session.get('username', 'User'))

@app.route('/mark_suggestion_complete/<int:suggestion_id>')
@login_required
def mark_suggestion_complete(suggestion_id):
    """Mark a suggestion as completed"""
    connection = get_db_connection()
    if connection:
        try:
            cursor = connection.cursor()
            cursor.execute("""
                UPDATE personalized_suggestions 
                SET is_completed = TRUE, updated_at = CURRENT_TIMESTAMP 
                WHERE id = %s AND user_id = %s
            """, (suggestion_id, session['user_id']))
            connection.commit()
            cursor.close()
            connection.close()
            flash('Suggestion marked as completed!', 'success')
        except Exception as e:
            print(f"Error marking suggestion complete: {e}")
            flash('Error updating suggestion', 'error')
    
    return redirect(url_for('personalized_suggestions'))

@app.route('/refresh_suggestions')
@login_required
def refresh_suggestions():
    """Generate new personalized suggestions"""
    try:
        generate_personalized_suggestions(session['user_id'])
        flash('Suggestions refreshed based on your latest data!', 'success')
    except Exception as e:
        print(f"Error refreshing suggestions: {e}")
        flash('Error refreshing suggestions', 'error')
    
    return redirect(url_for('personalized_suggestions'))

if __name__ == "__main__":
    # Initialize database on startup
    init_database()
    app.run(debug=True, port=5000, host="127.0.0.1")
