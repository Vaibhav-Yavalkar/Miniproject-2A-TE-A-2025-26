# 🧠 Mental Health Prediction using Machine Learning

This project is aimed at predicting mental health conditions using machine learning techniques. It uses survey data and builds a classification model to assist healthcare professionals in early detection of mental health issues.

## 📁 Project Structure

app.py 

from flask import Flask, render\_template, request, redirect, url\_for, session, flash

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



app = Flask(\_\_name\_\_, template\_folder='templates')

app.config.from\_object(Config)



\# Resolve paths relative to this file so it works regardless of CWD

current\_dir = os.path.dirname(os.path.abspath(\_\_file\_\_))

model\_path = os.path.join(current\_dir, "model.pkl")

feature\_values\_path = os.path.join(current\_dir, "feature\_values.pkl")



\# Database connection function

def get\_db\_connection():

&nbsp;   try:

&nbsp;       connection = mysql.connector.connect(

&nbsp;           host="127.0.0.1",

&nbsp;           user="root",

&nbsp;           password="12345",

&nbsp;           database="mental\_health\_db"

&nbsp;       )

&nbsp;       return connection

&nbsp;   except Error as e:

&nbsp;       print(f"Error connecting to MySQL: {e}")

&nbsp;       return None



\# Initialize database tables

def init\_database():

&nbsp;   connection = get\_db\_connection()

&nbsp;   if connection:

&nbsp;       try:

&nbsp;           cursor = connection.cursor()

&nbsp;           

&nbsp;           # Create users table

&nbsp;           cursor.execute("""

&nbsp;               CREATE TABLE IF NOT EXISTS users (

&nbsp;                   id INT AUTO\_INCREMENT PRIMARY KEY,

&nbsp;                   username VARCHAR(50) UNIQUE NOT NULL,

&nbsp;                   password VARCHAR(255) NOT NULL,

&nbsp;                   email VARCHAR(100) UNIQUE NOT NULL,

&nbsp;                   created\_at TIMESTAMP DEFAULT CURRENT\_TIMESTAMP,

&nbsp;                   is\_active BOOLEAN DEFAULT TRUE

&nbsp;               )

&nbsp;           """)

&nbsp;           

&nbsp;           # Create user\_sessions table

&nbsp;           cursor.execute("""

&nbsp;               CREATE TABLE IF NOT EXISTS user\_sessions (

&nbsp;                   id INT AUTO\_INCREMENT PRIMARY KEY,

&nbsp;                   user\_id INT,

&nbsp;                   session\_token VARCHAR(255) UNIQUE NOT NULL,

&nbsp;                   created\_at TIMESTAMP DEFAULT CURRENT\_TIMESTAMP,

&nbsp;                   expires\_at TIMESTAMP,

&nbsp;                   FOREIGN KEY (user\_id) REFERENCES users(id) ON DELETE CASCADE

&nbsp;               )

&nbsp;           """)

&nbsp;           

&nbsp;           # Insert default admin user if not exists

&nbsp;           cursor.execute("SELECT \* FROM users WHERE username = 'admin'")

&nbsp;           if not cursor.fetchone():

&nbsp;               hashed\_password = hashlib.sha256('admin123'.encode()).hexdigest()

&nbsp;               cursor.execute("""

&nbsp;                   INSERT INTO users (username, password, email) VALUES 

&nbsp;                   ('admin', %s, 'admin@mentalhealth.com')

&nbsp;               """, (hashed\_password,))

&nbsp;           

&nbsp;           connection.commit()

&nbsp;           cursor.close()

&nbsp;           connection.close()

&nbsp;           print("Database initialized successfully!")

&nbsp;           

&nbsp;       except Error as e:

&nbsp;           print(f"Error initializing database: {e}")



\# Load ML model

try:

&nbsp;   model = pickle.load(open(model\_path, "rb"))

&nbsp;   ct = joblib.load(feature\_values\_path)

&nbsp;   print("ML model loaded successfully!")

except Exception as e:

&nbsp;   print(f"Error loading ML model: {e}")

&nbsp;   model = None

&nbsp;   ct = None



\# Authentication decorator

def login\_required(f):

&nbsp;   def decorated\_function(\*args, \*\*kwargs):

&nbsp;       if 'user\_id' not in session:

&nbsp;           return redirect(url\_for('login'))

&nbsp;       return f(\*args, \*\*kwargs)

&nbsp;   decorated\_function.\_\_name\_\_ = f.\_\_name\_\_

&nbsp;   return decorated\_function



\# Routes

@app.route('/')

def logo():

&nbsp;   return render\_template("logo.html")



@app.route('/login', methods=\['GET', 'POST'])

def login():

&nbsp;   if request.method == 'POST':

&nbsp;       username = request.form\['username']

&nbsp;       password = request.form\['password']

&nbsp;       

&nbsp;       # Hash the password

&nbsp;       hashed\_password = hashlib.sha256(password.encode()).hexdigest()

&nbsp;       

&nbsp;       connection = get\_db\_connection()

&nbsp;       if connection:

&nbsp;           try:

&nbsp;               cursor = connection.cursor(dictionary=True)

&nbsp;               cursor.execute("SELECT \* FROM users WHERE username = %s AND password = %s AND is\_active = TRUE", 

&nbsp;                            (username, hashed\_password))

&nbsp;               user = cursor.fetchone()

&nbsp;               

&nbsp;               if user:

&nbsp;                   # Create session

&nbsp;                   session\_token = secrets.token\_urlsafe(32)

&nbsp;                   expires\_at = datetime.now() + timedelta(hours=24)

&nbsp;                   

&nbsp;                   cursor.execute("""

&nbsp;                       INSERT INTO user\_sessions (user\_id, session\_token, expires\_at) 

&nbsp;                       VALUES (%s, %s, %s)

&nbsp;                   """, (user\['id'], session\_token, expires\_at))

&nbsp;                   

&nbsp;                   connection.commit()

&nbsp;                   

&nbsp;                   session\['user\_id'] = user\['id']

&nbsp;                   session\['username'] = user\['username']

&nbsp;                   session\['session\_token'] = session\_token

&nbsp;                   

&nbsp;                   return redirect(url\_for('home'))

&nbsp;               else:

&nbsp;                   return render\_template("login.html", message="Invalid username or password")

&nbsp;                   

&nbsp;           except Error as e:

&nbsp;               print(f"Database error: {e}")

&nbsp;               return render\_template("login.html", message="Database error occurred")

&nbsp;           finally:

&nbsp;               cursor.close()

&nbsp;               connection.close()

&nbsp;       else:

&nbsp;           return render\_template("login.html", message="Database connection failed")

&nbsp;   

&nbsp;   return render\_template("login.html")



@app.route('/register', methods=\['GET', 'POST'])

def register():

&nbsp;   if request.method == 'POST':

&nbsp;       username = request.form\['username']

&nbsp;       email = request.form\['email']

&nbsp;       password = request.form\['password']

&nbsp;       confirm\_password = request.form\['confirm\_password']

&nbsp;       

&nbsp;       if password != confirm\_password:

&nbsp;           return render\_template("register.html", message="Passwords do not match")

&nbsp;       

&nbsp;       if len(password) < 6:

&nbsp;           return render\_template("register.html", message="Password must be at least 6 characters")

&nbsp;       

&nbsp;       # Hash the password

&nbsp;       hashed\_password = hashlib.sha256(password.encode()).hexdigest()

&nbsp;       

&nbsp;       connection = get\_db\_connection()

&nbsp;       if connection:

&nbsp;           try:

&nbsp;               cursor = connection.cursor()

&nbsp;               

&nbsp;               # Check if username already exists

&nbsp;               cursor.execute("SELECT \* FROM users WHERE username = %s", (username,))

&nbsp;               if cursor.fetchone():

&nbsp;                   return render\_template("register.html", message="Username already exists")

&nbsp;               

&nbsp;               # Check if email already exists

&nbsp;               cursor.execute("SELECT \* FROM users WHERE email = %s", (email,))

&nbsp;               if cursor.fetchone():

&nbsp;                   return render\_template("register.html", message="Email already exists")

&nbsp;               

&nbsp;               # Insert new user

&nbsp;               cursor.execute("""

&nbsp;                   INSERT INTO users (username, password, email) 

&nbsp;                   VALUES (%s, %s, %s)

&nbsp;               """, (username, hashed\_password, email))

&nbsp;               

&nbsp;               connection.commit()

&nbsp;               return render\_template("login.html", message="Registration successful! Please login.")

&nbsp;               

&nbsp;           except Error as e:

&nbsp;               print(f"Database error: {e}")

&nbsp;               return render\_template("register.html", message="Database error occurred")

&nbsp;           finally:

&nbsp;               cursor.close()

&nbsp;               connection.close()

&nbsp;       else:

&nbsp;           return render\_template("register.html", message="Database connection failed")

&nbsp;   

&nbsp;   return render\_template("register.html")



@app.route('/logout')

def logout():

&nbsp;   if 'session\_token' in session:

&nbsp;       connection = get\_db\_connection()

&nbsp;       if connection:

&nbsp;           try:

&nbsp;               cursor = connection.cursor()

&nbsp;               cursor.execute("DELETE FROM user\_sessions WHERE session\_token = %s", (session\['session\_token'],))

&nbsp;               connection.commit()

&nbsp;           except Error as e:

&nbsp;               print(f"Error logging out: {e}")

&nbsp;           finally:

&nbsp;               cursor.close()

&nbsp;               connection.close()

&nbsp;   

&nbsp;   session.clear()

&nbsp;   return redirect(url\_for('logo'))



@app.route('/home')

@login\_required

def home():

&nbsp;   return render\_template("home.html")



@app.route('/pred')

@login\_required

def pred():

&nbsp;   return render\_template("index.html")



@app.route('/out', methods=\["POST"])

@login\_required

def output():

&nbsp;   if not model or not ct:

&nbsp;       return "❌ Error: ML model not loaded"

&nbsp;   

&nbsp;   try:

&nbsp;       # ✅ Get and validate age

&nbsp;       age\_value = request.form\["age"]

&nbsp;       try:

&nbsp;           age = float(age\_value)

&nbsp;       except ValueError:

&nbsp;           return f"❌ Error: Invalid age value '{age\_value}'"



&nbsp;       # ✅ Extract form inputs (without 'leave')

&nbsp;       data = \[\[

&nbsp;           age,

&nbsp;           request.form\["gender"],

&nbsp;           request.form\["self\_employed"],

&nbsp;           request.form\["family\_history"],

&nbsp;           request.form\["work\_interfere"],

&nbsp;           request.form\["no\_employees"],

&nbsp;           request.form\["remote\_work"],

&nbsp;           request.form\["tech\_company"],

&nbsp;           request.form\["benefits"],

&nbsp;           request.form\["care\_options"],

&nbsp;           request.form\["wellness\_program"],

&nbsp;           request.form\["seek\_help"],

&nbsp;           request.form\["anonymity"],

&nbsp;           request.form\["mental\_health\_consequence"],

&nbsp;           request.form\["phys\_health\_consequence"],

&nbsp;           request.form\["coworkers"],

&nbsp;           request.form\["supervisor"],

&nbsp;           request.form\["mental\_health\_interview"],

&nbsp;           request.form\["phys\_health\_interview"],

&nbsp;           request.form\["mental\_vs\_physical"],

&nbsp;           request.form\["obs\_consequence"]

&nbsp;       ]]



&nbsp;       # ✅ Column names — ensure matches what model expects

&nbsp;       feature\_cols = \[

&nbsp;           'Age', 'Gender', 'self\_employed', 'family\_history', 'work\_interfere',

&nbsp;           'no\_employees', 'remote\_work', 'tech\_company', 'benefits', 'care\_options',

&nbsp;           'wellness\_program', 'seek\_help', 'anonymity',

&nbsp;           'mental\_health\_consequence', 'phys\_health\_consequence', 'coworkers',

&nbsp;           'supervisor', 'mental\_health\_interview', 'phys\_health\_interview',

&nbsp;           'mental\_vs\_physical', 'obs\_consequence'

&nbsp;       ]



&nbsp;       # ✅ Convert to DataFrame

&nbsp;       df = pd.DataFrame(data, columns=feature\_cols)



&nbsp;       # ✅ Transform and predict

&nbsp;       transformed = ct.transform(df)

&nbsp;       prediction = model.predict(transformed)\[0]



&nbsp;       result = "requires" if prediction == 1 else "doesn't require"

&nbsp;       return render\_template("output.html", y=f"This person {result} mental health treatment.")



&nbsp;   except Exception as e:

&nbsp;       return f"❌ Error: {str(e)}"



if \_\_name\_\_ == "\_\_main\_\_":

&nbsp;   # Initialize database on startup

&nbsp;   init\_database()

&nbsp;   app.run(debug=True, port=5000, host="127.0.0.1")







config.py

import os



class Config:

&nbsp;   SECRET\_KEY = 'your-secret-key-here'

&nbsp;   MYSQL\_HOST = 'localhost'

&nbsp;   MYSQL\_USER = 'root'

&nbsp;   MYSQL\_PASSWORD = 'your\_password'

&nbsp;   MYSQL\_DB = 'mental\_health\_db'

&nbsp;   MYSQL\_CURSORCLASS = 'DictCursor'





home.html

<!DOCTYPE html>

<html>

<head>

&nbsp;   <title>Mental Health Prediction</title>

&nbsp;   <style>

&nbsp;       body {

&nbsp;           background-color: #ffccd5;

&nbsp;           font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;

&nbsp;           text-align: center;

&nbsp;           padding: 50px;

&nbsp;       }

&nbsp;       button {

&nbsp;           padding: 10px 25px;

&nbsp;           font-size: 16px;

&nbsp;           border-radius: 8px;

&nbsp;           border: none;

&nbsp;           background-color: #fff;

&nbsp;           cursor: pointer;

&nbsp;       }

&nbsp;   </style>

</head>

<body>

&nbsp;   <h1><b>Mental Health Prediction</b></h1>

&nbsp;   <p>

&nbsp;       Mental health affects your emotional, psychological and social well-being. It impacts how we think, feel, and act.

&nbsp;       The impact of mental illness in the workplace includes decreased productivity and increased absenteeism.

&nbsp;   </p>

&nbsp;   

&nbsp;   <!-- ✅ Correct form to go to /pred -->

&nbsp;   <form action="/pred" method="GET">

&nbsp;       <button type="submit">Proceed</button>

&nbsp;   </form>

</body>

</html>





index.html



<!DOCTYPE html>

<html>

<head>

&nbsp;   <title>Mental Health Prediction - Form</title>

&nbsp;   <style>

&nbsp;       body {

&nbsp;           background-color: #e0f7fa;

&nbsp;           font-family: Arial, sans-serif;

&nbsp;           padding: 20px;

&nbsp;       }

&nbsp;       h2 {

&nbsp;           text-align: center;

&nbsp;           margin-bottom: 30px;

&nbsp;       }

&nbsp;       form {

&nbsp;           max-width: 700px;

&nbsp;           margin: auto;

&nbsp;           background-color: white;

&nbsp;           padding: 30px;

&nbsp;           border-radius: 10px;

&nbsp;           box-shadow: 0 0 10px rgba(0,0,0,0.2);

&nbsp;       }

&nbsp;       label {

&nbsp;           display: block;

&nbsp;           margin-top: 15px;

&nbsp;           font-weight: bold;

&nbsp;       }

&nbsp;       select, input {

&nbsp;           width: 100%;

&nbsp;           padding: 10px;

&nbsp;           margin-top: 5px;

&nbsp;           border-radius: 5px;

&nbsp;           border: 1px solid #ccc;

&nbsp;       }

&nbsp;       button {

&nbsp;           margin-top: 25px;

&nbsp;           padding: 12px 30px;

&nbsp;           background-color: #00796b;

&nbsp;           color: white;

&nbsp;           border: none;

&nbsp;           border-radius: 5px;

&nbsp;           font-size: 16px;

&nbsp;           cursor: pointer;

&nbsp;       }

&nbsp;       button:hover {

&nbsp;           background-color: #004d40;

&nbsp;       }

&nbsp;   </style>

</head>

<body>

&nbsp;   <h2>Mental Health Prediction Form</h2>

&nbsp;   <form action="/out" method="POST">

&nbsp;       <label for="age">Age:</label>

&nbsp;       <input type="number" name="age" required>



&nbsp;       <label for="gender">Gender:</label>

&nbsp;       <select name="gender" required>

&nbsp;           <option value="Male">Male</option>

&nbsp;           <option value="Female">Female</option>

&nbsp;           <option value="Other">Other</option>

&nbsp;       </select>



&nbsp;       <label for="self\_employed">Self Employed:</label>

&nbsp;       <select name="self\_employed">

&nbsp;           <option value="Yes">Yes</option>

&nbsp;           <option value="No">No</option>

&nbsp;       </select>



&nbsp;       <label for="family\_history">Family History of Mental Illness:</label>

&nbsp;       <select name="family\_history">

&nbsp;           <option value="Yes">Yes</option>

&nbsp;           <option value="No">No</option>

&nbsp;       </select>



&nbsp;       <label for="work\_interfere">Work Interfere:</label>

&nbsp;       <select name="work\_interfere">

&nbsp;           <option value="Often">Often</option>

&nbsp;           <option value="Rarely">Rarely</option>

&nbsp;           <option value="Never">Never</option>

&nbsp;           <option value="Sometimes">Sometimes</option>

&nbsp;       </select>



&nbsp;       <label for="no\_employees">No. of Employees:</label>

&nbsp;       <select name="no\_employees">

&nbsp;           <option value="1-5">1-5</option>

&nbsp;           <option value="6-25">6-25</option>

&nbsp;           <option value="26-100">26-100</option>

&nbsp;           <option value="100-500">100-500</option>

&nbsp;           <option value="500-1000">500-1000</option>

&nbsp;           <option value="More than 1000">More than 1000</option>

&nbsp;       </select>



&nbsp;       <label for="remote\_work">Remote Work:</label>

&nbsp;       <select name="remote\_work">

&nbsp;           <option value="Yes">Yes</option>

&nbsp;           <option value="No">No</option>

&nbsp;       </select>



&nbsp;       <label for="tech\_company">Tech Company:</label>

&nbsp;       <select name="tech\_company">

&nbsp;           <option value="Yes">Yes</option>

&nbsp;           <option value="No">No</option>

&nbsp;       </select>



&nbsp;       <label for="benefits">Benefits:</label>

&nbsp;       <select name="benefits">

&nbsp;           <option value="Yes">Yes</option>

&nbsp;           <option value="No">No</option>

&nbsp;           <option value="Don't know">Don't know</option>

&nbsp;       </select>



&nbsp;       <label for="care\_options">Care Options:</label>

&nbsp;       <select name="care\_options">

&nbsp;           <option value="Yes">Yes</option>

&nbsp;           <option value="No">No</option>

&nbsp;           <option value="Not sure">Not sure</option>

&nbsp;       </select>



&nbsp;       <label for="wellness\_program">Wellness Program:</label>

&nbsp;       <select name="wellness\_program">

&nbsp;           <option value="Yes">Yes</option>

&nbsp;           <option value="No">No</option>

&nbsp;           <option value="Don't know">Don't know</option>

&nbsp;       </select>



&nbsp;       <label for="seek\_help">Seek Help:</label>

&nbsp;       <select name="seek\_help">

&nbsp;           <option value="Yes">Yes</option>

&nbsp;           <option value="No">No</option>

&nbsp;           <option value="Don't know">Don't know</option>

&nbsp;       </select>



&nbsp;       <label for="anonymity">Anonymity:</label>

&nbsp;       <select name="anonymity">

&nbsp;           <option value="Yes">Yes</option>

&nbsp;           <option value="No">No</option>

&nbsp;           <option value="Don't know">Don't know</option>

&nbsp;       </select>



&nbsp;       <label for="leave">Leave:</label>

&nbsp;       <select name="leave">

&nbsp;           <option value="Very easy">Very easy</option>

&nbsp;           <option value="Somewhat easy">Somewhat easy</option>

&nbsp;           <option value="Somewhat difficult">Somewhat difficult</option>

&nbsp;           <option value="Very difficult">Very difficult</option>

&nbsp;           <option value="Don't know">Don't know</option>

&nbsp;       </select>



&nbsp;       <label for="mental\_health\_consequence">Mental Health Consequence:</label>

&nbsp;       <select name="mental\_health\_consequence">

&nbsp;           <option value="Yes">Yes</option>

&nbsp;           <option value="No">No</option>

&nbsp;           <option value="Maybe">Maybe</option>

&nbsp;       </select>



&nbsp;       <label for="phys\_health\_consequence">Physical Health Consequence:</label>

&nbsp;       <select name="phys\_health\_consequence">

&nbsp;           <option value="Yes">Yes</option>

&nbsp;           <option value="No">No</option>

&nbsp;           <option value="Maybe">Maybe</option>

&nbsp;       </select>



&nbsp;       <label for="coworkers">Coworkers:</label>

&nbsp;       <select name="coworkers">

&nbsp;           <option value="Yes">Yes</option>

&nbsp;           <option value="No">No</option>

&nbsp;           <option value="Some of them">Some of them</option>

&nbsp;       </select>



&nbsp;       <label for="supervisor">Supervisor:</label>

&nbsp;       <select name="supervisor">

&nbsp;           <option value="Yes">Yes</option>

&nbsp;           <option value="No">No</option>

&nbsp;           <option value="Some of them">Some of them</option>

&nbsp;       </select>



&nbsp;       <label for="mental\_health\_interview">Mental Health Interview:</label>

&nbsp;       <select name="mental\_health\_interview">

&nbsp;           <option value="Yes">Yes</option>

&nbsp;           <option value="No">No</option>

&nbsp;           <option value="Maybe">Maybe</option>

&nbsp;       </select>



&nbsp;       <label for="phys\_health\_interview">Physical Health Interview:</label>

&nbsp;       <select name="phys\_health\_interview">

&nbsp;           <option value="Yes">Yes</option>

&nbsp;           <option value="No">No</option>

&nbsp;           <option value="Maybe">Maybe</option>

&nbsp;       </select>



&nbsp;       <label for="mental\_vs\_physical">Mental vs Physical:</label>

&nbsp;       <select name="mental\_vs\_physical">

&nbsp;           <option value="Yes">Yes</option>

&nbsp;           <option value="No">No</option>

&nbsp;           <option value="Don't know">Don't know</option>

&nbsp;       </select>



&nbsp;       <label for="obs\_consequence">Observed Consequences:</label>

&nbsp;       <select name="obs\_consequence">

&nbsp;           <option value="Yes">Yes</option>

&nbsp;           <option value="No">No</option>

&nbsp;       </select>



&nbsp;       <button type="submit">Predict</button>

&nbsp;   </form>

</body>

</html>





login.html



<!DOCTYPE html>

<html lang="en">

<head>

&nbsp;   <meta charset="UTF-8">

&nbsp;   <meta name="viewport" content="width=device-width, initial-scale=1.0">

&nbsp;   <title>Login - Mental Health Prediction</title>

&nbsp;   <style>

&nbsp;       \* {

&nbsp;           margin: 0;

&nbsp;           padding: 0;

&nbsp;           box-sizing: border-box;

&nbsp;       }



&nbsp;       body {

&nbsp;           font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;

&nbsp;           background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);

&nbsp;           min-height: 100vh;

&nbsp;           display: flex;

&nbsp;           align-items: center;

&nbsp;           justify-content: center;

&nbsp;           padding: 20px;

&nbsp;       }



&nbsp;       .login-container {

&nbsp;           background: rgba(255, 255, 255, 0.95);

&nbsp;           padding: 50px 40px;

&nbsp;           border-radius: 20px;

&nbsp;           box-shadow: 0 20px 40px rgba(0, 0, 0, 0.1);

&nbsp;           backdrop-filter: blur(10px);

&nbsp;           width: 100%;

&nbsp;           max-width: 400px;

&nbsp;           animation: fadeInUp 0.6s ease-out;

&nbsp;       }



&nbsp;       .logo-section {

&nbsp;           text-align: center;

&nbsp;           margin-bottom: 30px;

&nbsp;       }



&nbsp;       .logo {

&nbsp;           width: 80px;

&nbsp;           height: 80px;

&nbsp;           background: linear-gradient(45deg, #667eea, #764ba2);

&nbsp;           border-radius: 50%;

&nbsp;           display: flex;

&nbsp;           align-items: center;

&nbsp;           justify-content: center;

&nbsp;           font-size: 40px;

&nbsp;           color: white;

&nbsp;           margin: 0 auto 15px;

&nbsp;           box-shadow: 0 5px 15px rgba(102, 126, 234, 0.3);

&nbsp;       }



&nbsp;       .title {

&nbsp;           font-size: 28px;

&nbsp;           font-weight: bold;

&nbsp;           color: #333;

&nbsp;           margin-bottom: 10px;

&nbsp;       }



&nbsp;       .subtitle {

&nbsp;           color: #666;

&nbsp;           font-size: 16px;

&nbsp;       }



&nbsp;       .form-group {

&nbsp;           margin-bottom: 25px;

&nbsp;       }



&nbsp;       .form-group label {

&nbsp;           display: block;

&nbsp;           margin-bottom: 8px;

&nbsp;           color: #333;

&nbsp;           font-weight: 600;

&nbsp;           font-size: 14px;

&nbsp;       }



&nbsp;       .form-group input {

&nbsp;           width: 100%;

&nbsp;           padding: 15px;

&nbsp;           border: 2px solid #e1e5e9;

&nbsp;           border-radius: 10px;

&nbsp;           font-size: 16px;

&nbsp;           transition: all 0.3s ease;

&nbsp;           background: white;

&nbsp;       }



&nbsp;       .form-group input:focus {

&nbsp;           outline: none;

&nbsp;           border-color: #667eea;

&nbsp;           box-shadow: 0 0 0 3px rgba(102, 126, 234, 0.1);

&nbsp;       }



&nbsp;       .form-group input.error {

&nbsp;           border-color: #e74c3c;

&nbsp;       }



&nbsp;       .error-message {

&nbsp;           color: #e74c3c;

&nbsp;           font-size: 14px;

&nbsp;           margin-top: 5px;

&nbsp;           display: none;

&nbsp;       }



&nbsp;       .login-btn {

&nbsp;           width: 100%;

&nbsp;           padding: 15px;

&nbsp;           background: linear-gradient(45deg, #667eea, #764ba2);

&nbsp;           color: white;

&nbsp;           border: none;

&nbsp;           border-radius: 10px;

&nbsp;           font-size: 16px;

&nbsp;           font-weight: 600;

&nbsp;           cursor: pointer;

&nbsp;           transition: all 0.3s ease;

&nbsp;           margin-bottom: 20px;

&nbsp;       }



&nbsp;       .login-btn:hover {

&nbsp;           transform: translateY(-2px);

&nbsp;           box-shadow: 0 8px 25px rgba(102, 126, 234, 0.3);

&nbsp;       }



&nbsp;       .login-btn:disabled {

&nbsp;           opacity: 0.6;

&nbsp;           cursor: not-allowed;

&nbsp;           transform: none;

&nbsp;       }



&nbsp;       .divider {

&nbsp;           text-align: center;

&nbsp;           margin: 25px 0;

&nbsp;           position: relative;

&nbsp;       }



&nbsp;       .divider::before {

&nbsp;           content: '';

&nbsp;           position: absolute;

&nbsp;           top: 50%;

&nbsp;           left: 0;

&nbsp;           right: 0;

&nbsp;           height: 1px;

&nbsp;           background: #e1e5e9;

&nbsp;       }



&nbsp;       .divider span {

&nbsp;           background: white;

&nbsp;           padding: 0 15px;

&nbsp;           color: #666;

&nbsp;           font-size: 14px;

&nbsp;       }



&nbsp;       .links {

&nbsp;           text-align: center;

&nbsp;       }



&nbsp;       .links a {

&nbsp;           color: #667eea;

&nbsp;           text-decoration: none;

&nbsp;           font-size: 14px;

&nbsp;           margin: 0 10px;

&nbsp;           transition: color 0.3s ease;

&nbsp;       }



&nbsp;       .links a:hover {

&nbsp;           color: #764ba2;

&nbsp;       }



&nbsp;       .alert {

&nbsp;           padding: 15px;

&nbsp;           border-radius: 10px;

&nbsp;           margin-bottom: 20px;

&nbsp;           font-size: 14px;

&nbsp;           display: none;

&nbsp;       }



&nbsp;       .alert-success {

&nbsp;           background: #d4edda;

&nbsp;           color: #155724;

&nbsp;           border: 1px solid #c3e6cb;

&nbsp;       }



&nbsp;       .alert-error {

&nbsp;           background: #f8d7da;

&nbsp;           color: #721c24;

&nbsp;           border: 1px solid #f5c6cb;

&nbsp;       }



&nbsp;       .back-link {

&nbsp;           position: absolute;

&nbsp;           top: 20px;

&nbsp;           left: 20px;

&nbsp;           color: white;

&nbsp;           text-decoration: none;

&nbsp;           font-size: 16px;

&nbsp;           display: flex;

&nbsp;           align-items: center;

&nbsp;           gap: 8px;

&nbsp;           transition: opacity 0.3s ease;

&nbsp;       }



&nbsp;       .back-link:hover {

&nbsp;           opacity: 0.8;

&nbsp;       }



&nbsp;       @keyframes fadeInUp {

&nbsp;           from {

&nbsp;               opacity: 0;

&nbsp;               transform: translateY(30px);

&nbsp;           }

&nbsp;           to {

&nbsp;               opacity: 1;

&nbsp;               transform: translateY(0);

&nbsp;           }

&nbsp;       }



&nbsp;       @media (max-width: 480px) {

&nbsp;           .login-container {

&nbsp;               padding: 30px 20px;

&nbsp;           }

&nbsp;           

&nbsp;           .title {

&nbsp;               font-size: 24px;

&nbsp;           }

&nbsp;       }

&nbsp;   </style>

</head>

<body>

&nbsp;   <a href="/" class="back-link">

&nbsp;       ← Back to Home

&nbsp;   </a>



&nbsp;   <div class="login-container">

&nbsp;       <div class="logo-section">

&nbsp;           <div class="logo">🧠</div>

&nbsp;           <h1 class="title">Welcome Back</h1>

&nbsp;           <p class="subtitle">Sign in to your account</p>

&nbsp;       </div>



&nbsp;       {% if message %}

&nbsp;       <div class="alert alert-{{ 'success' if 'success' in message else 'error' }}">

&nbsp;           {{ message }}

&nbsp;       </div>

&nbsp;       {% endif %}



&nbsp;       <form id="loginForm" method="POST" action="/login">

&nbsp;           <div class="form-group">

&nbsp;               <label for="username">Username</label>

&nbsp;               <input type="text" id="username" name="username" required>

&nbsp;               <div class="error-message" id="username-error"></div>

&nbsp;           </div>



&nbsp;           <div class="form-group">

&nbsp;               <label for="password">Password</label>

&nbsp;               <input type="password" id="password" name="password" required>

&nbsp;               <div class="error-message" id="password-error"></div>

&nbsp;           </div>



&nbsp;           <button type="submit" class="login-btn" id="loginBtn">

&nbsp;               Sign In

&nbsp;           </button>

&nbsp;       </form>



&nbsp;       <div class="divider">

&nbsp;           <span>or</span>

&nbsp;       </div>



&nbsp;       <div class="links">

&nbsp;           <a href="/register">Create Account</a>

&nbsp;           <a href="/forgot-password">Forgot Password?</a>

&nbsp;       </div>

&nbsp;   </div>



&nbsp;   <script>

&nbsp;       document.getElementById('loginForm').addEventListener('submit', function(e) {

&nbsp;           const username = document.getElementById('username').value.trim();

&nbsp;           const password = document.getElementById('password').value.trim();

&nbsp;           let isValid = true;



&nbsp;           // Reset error messages

&nbsp;           document.querySelectorAll('.error-message').forEach(el => el.style.display = 'none');

&nbsp;           document.querySelectorAll('input').forEach(el => el.classList.remove('error'));



&nbsp;           // Validate username

&nbsp;           if (!username) {

&nbsp;               document.getElementById('username-error').textContent = 'Username is required';

&nbsp;               document.getElementById('username-error').style.display = 'block';

&nbsp;               document.getElementById('username').classList.add('error');

&nbsp;               isValid = false;

&nbsp;           }



&nbsp;           // Validate password

&nbsp;           if (!password) {

&nbsp;               document.getElementById('password-error').textContent = 'Password is required';

&nbsp;               document.getElementById('password-error').style.display = 'block';

&nbsp;               document.getElementById('password').classList.add('error');

&nbsp;               isValid = false;

&nbsp;           } else if (password.length < 6) {

&nbsp;               document.getElementById('password-error').textContent = 'Password must be at least 6 characters';

&nbsp;               document.getElementById('password-error').style.display = 'block';

&nbsp;               document.getElementById('password').classList.add('error');

&nbsp;               isValid = false;

&nbsp;           }



&nbsp;           if (!isValid) {

&nbsp;               e.preventDefault();

&nbsp;           } else {

&nbsp;               document.getElementById('loginBtn').disabled = true;

&nbsp;               document.getElementById('loginBtn').textContent = 'Signing In...';

&nbsp;           }

&nbsp;       });

&nbsp;   </script>

</body>

</html>





logo.html



<!DOCTYPE html>

<html lang="en">

<head>

&nbsp;   <meta charset="UTF-8">

&nbsp;   <meta name="viewport" content="width=device-width, initial-scale=1.0">

&nbsp;   <title>Mental Health Prediction - Welcome</title>

&nbsp;   <style>

&nbsp;       \* {

&nbsp;           margin: 0;

&nbsp;           padding: 0;

&nbsp;           box-sizing: border-box;

&nbsp;       }



&nbsp;       body {

&nbsp;           font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;

&nbsp;           background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);

&nbsp;           min-height: 100vh;

&nbsp;           display: flex;

&nbsp;           align-items: center;

&nbsp;           justify-content: center;

&nbsp;           overflow: hidden;

&nbsp;       }



&nbsp;       .logo-container {

&nbsp;           text-align: center;

&nbsp;           background: rgba(255, 255, 255, 0.95);

&nbsp;           padding: 60px 40px;

&nbsp;           border-radius: 20px;

&nbsp;           box-shadow: 0 20px 40px rgba(0, 0, 0, 0.1);

&nbsp;           backdrop-filter: blur(10px);

&nbsp;           animation: fadeInUp 1s ease-out;

&nbsp;           max-width: 500px;

&nbsp;           width: 90%;

&nbsp;       }



&nbsp;       .logo {

&nbsp;           width: 150px;

&nbsp;           height: 150px;

&nbsp;           margin: 0 auto 30px;

&nbsp;           background: linear-gradient(45deg, #667eea, #764ba2);

&nbsp;           border-radius: 50%;

&nbsp;           display: flex;

&nbsp;           align-items: center;

&nbsp;           justify-content: center;

&nbsp;           font-size: 60px;

&nbsp;           color: white;

&nbsp;           box-shadow: 0 10px 30px rgba(102, 126, 234, 0.3);

&nbsp;           animation: pulse 2s infinite;

&nbsp;       }



&nbsp;       .logo-text {

&nbsp;           font-size: 36px;

&nbsp;           font-weight: bold;

&nbsp;           color: #333;

&nbsp;           margin-bottom: 15px;

&nbsp;           background: linear-gradient(45deg, #667eea, #764ba2);

&nbsp;           -webkit-background-clip: text;

&nbsp;           -webkit-text-fill-color: transparent;

&nbsp;           background-clip: text;

&nbsp;       }



&nbsp;       .tagline {

&nbsp;           font-size: 18px;

&nbsp;           color: #666;

&nbsp;           margin-bottom: 40px;

&nbsp;           line-height: 1.6;

&nbsp;       }



&nbsp;       .buttons {

&nbsp;           display: flex;

&nbsp;           gap: 20px;

&nbsp;           justify-content: center;

&nbsp;           flex-wrap: wrap;

&nbsp;       }



&nbsp;       .btn {

&nbsp;           padding: 15px 30px;

&nbsp;           border: none;

&nbsp;           border-radius: 50px;

&nbsp;           font-size: 16px;

&nbsp;           font-weight: 600;

&nbsp;           cursor: pointer;

&nbsp;           transition: all 0.3s ease;

&nbsp;           text-decoration: none;

&nbsp;           display: inline-block;

&nbsp;       }



&nbsp;       .btn-primary {

&nbsp;           background: linear-gradient(45deg, #667eea, #764ba2);

&nbsp;           color: white;

&nbsp;           box-shadow: 0 5px 15px rgba(102, 126, 234, 0.3);

&nbsp;       }



&nbsp;       .btn-primary:hover {

&nbsp;           transform: translateY(-2px);

&nbsp;           box-shadow: 0 8px 25px rgba(102, 126, 234, 0.4);

&nbsp;       }



&nbsp;       .btn-secondary {

&nbsp;           background: transparent;

&nbsp;           color: #667eea;

&nbsp;           border: 2px solid #667eea;

&nbsp;       }



&nbsp;       .btn-secondary:hover {

&nbsp;           background: #667eea;

&nbsp;           color: white;

&nbsp;           transform: translateY(-2px);

&nbsp;       }



&nbsp;       .features {

&nbsp;           margin-top: 40px;

&nbsp;           display: grid;

&nbsp;           grid-template-columns: repeat(auto-fit, minmax(150px, 1fr));

&nbsp;           gap: 20px;

&nbsp;       }



&nbsp;       .feature {

&nbsp;           text-align: center;

&nbsp;           padding: 20px;

&nbsp;           background: rgba(102, 126, 234, 0.1);

&nbsp;           border-radius: 15px;

&nbsp;           transition: transform 0.3s ease;

&nbsp;       }



&nbsp;       .feature:hover {

&nbsp;           transform: translateY(-5px);

&nbsp;       }



&nbsp;       .feature-icon {

&nbsp;           font-size: 30px;

&nbsp;           margin-bottom: 10px;

&nbsp;           color: #667eea;

&nbsp;       }



&nbsp;       .feature-title {

&nbsp;           font-weight: 600;

&nbsp;           color: #333;

&nbsp;           margin-bottom: 5px;

&nbsp;       }



&nbsp;       .feature-desc {

&nbsp;           font-size: 14px;

&nbsp;           color: #666;

&nbsp;       }



&nbsp;       @keyframes fadeInUp {

&nbsp;           from {

&nbsp;               opacity: 0;

&nbsp;               transform: translateY(30px);

&nbsp;           }

&nbsp;           to {

&nbsp;               opacity: 1;

&nbsp;               transform: translateY(0);

&nbsp;           }

&nbsp;       }



&nbsp;       @keyframes pulse {

&nbsp;           0%, 100% {

&nbsp;               transform: scale(1);

&nbsp;           }

&nbsp;           50% {

&nbsp;               transform: scale(1.05);

&nbsp;           }

&nbsp;       }



&nbsp;       @media (max-width: 768px) {

&nbsp;           .logo-container {

&nbsp;               padding: 40px 20px;

&nbsp;           }

&nbsp;           

&nbsp;           .logo-text {

&nbsp;               font-size: 28px;

&nbsp;           }

&nbsp;           

&nbsp;           .buttons {

&nbsp;               flex-direction: column;

&nbsp;               align-items: center;

&nbsp;           }

&nbsp;           

&nbsp;           .btn {

&nbsp;               width: 100%;

&nbsp;               max-width: 250px;

&nbsp;           }

&nbsp;       }

&nbsp;   </style>

</head>

<body>

&nbsp;   <div class="logo-container">

&nbsp;       <div class="logo">🧠</div>

&nbsp;       <h1 class="logo-text">Mental Health Prediction</h1>

&nbsp;       <p class="tagline">

&nbsp;           Advanced AI-powered mental health assessment and prediction system. 

&nbsp;           Get personalized insights and recommendations for better mental well-being.

&nbsp;       </p>

&nbsp;       

&nbsp;       <div class="buttons">

&nbsp;           <a href="/login" class="btn btn-primary">Login</a>

&nbsp;           <a href="/register" class="btn btn-secondary">Register</a>

&nbsp;       </div>



&nbsp;       <div class="features">

&nbsp;           <div class="feature">

&nbsp;               <div class="feature-icon">🔬</div>

&nbsp;               <div class="feature-title">AI Analysis</div>

&nbsp;               <div class="feature-desc">Advanced machine learning algorithms</div>

&nbsp;           </div>

&nbsp;           <div class="feature">

&nbsp;               <div class="feature-icon">🔒</div>

&nbsp;               <div class="feature-title">Secure</div>

&nbsp;               <div class="feature-desc">Your data is protected</div>

&nbsp;           </div>

&nbsp;           <div class="feature">

&nbsp;               <div class="feature-icon">📊</div>

&nbsp;               <div class="feature-title">Accurate</div>

&nbsp;               <div class="feature-desc">High prediction accuracy</div>

&nbsp;           </div>

&nbsp;       </div>

&nbsp;   </div>

</body>

</html>





output.html

<!DOCTYPE html>

<html>

<head>

&nbsp;   <title>Prediction Result</title>

&nbsp;   <style>

&nbsp;       body {

&nbsp;           background-color: #e3f2fd;

&nbsp;           font-family: 'Segoe UI', sans-serif;

&nbsp;           text-align: center;

&nbsp;           padding: 50px;

&nbsp;       }



&nbsp;       .result-box {

&nbsp;           margin: auto;

&nbsp;           background-color: white;

&nbsp;           padding: 30px;

&nbsp;           border-radius: 15px;

&nbsp;           box-shadow: 0 0 15px rgba(0,0,0,0.1);

&nbsp;           max-width: 600px;

&nbsp;           width: 90%;

&nbsp;       }



&nbsp;       h2 {

&nbsp;           color: #01579b;

&nbsp;           margin-bottom: 20px;

&nbsp;       }



&nbsp;       p {

&nbsp;           font-size: 22px;

&nbsp;           color: #424242;

&nbsp;       }



&nbsp;       a {

&nbsp;           display: inline-block;

&nbsp;           margin-top: 30px;

&nbsp;           padding: 12px 30px;

&nbsp;           text-decoration: none;

&nbsp;           background-color: #1976d2;

&nbsp;           color: white;

&nbsp;           border-radius: 8px;

&nbsp;           font-weight: bold;

&nbsp;           transition: background-color 0.3s ease;

&nbsp;       }



&nbsp;       a:hover {

&nbsp;           background-color: #0d47a1;

&nbsp;       }

&nbsp;   </style>

</head>

<body>

&nbsp;   <div class="result-box">

&nbsp;       <h2>Prediction Result</h2>

&nbsp;       <p>{{ y }}</p>

&nbsp;       <a href="/">Back to Home</a>

&nbsp;   </div>

</body>

</html>



register.html



<!DOCTYPE html>

<html lang="en">

<head>

&nbsp;   <meta charset="UTF-8">

&nbsp;   <meta name="viewport" content="width=device-width, initial-scale=1.0">

&nbsp;   <title>Register - Mental Health Prediction</title>

&nbsp;   <style>

&nbsp;       \* {

&nbsp;           margin: 0;

&nbsp;           padding: 0;

&nbsp;           box-sizing: border-box;

&nbsp;       }



&nbsp;       body {

&nbsp;           font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;

&nbsp;           background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);

&nbsp;           min-height: 100vh;

&nbsp;           display: flex;

&nbsp;           align-items: center;

&nbsp;           justify-content: center;

&nbsp;           padding: 20px;

&nbsp;       }



&nbsp;       .register-container {

&nbsp;           background: rgba(255, 255, 255, 0.95);

&nbsp;           padding: 50px 40px;

&nbsp;           border-radius: 20px;

&nbsp;           box-shadow: 0 20px 40px rgba(0, 0, 0, 0.1);

&nbsp;           backdrop-filter: blur(10px);

&nbsp;           width: 100%;

&nbsp;           max-width: 450px;

&nbsp;           animation: fadeInUp 0.6s ease-out;

&nbsp;       }



&nbsp;       .logo-section {

&nbsp;           text-align: center;

&nbsp;           margin-bottom: 30px;

&nbsp;       }



&nbsp;       .logo {

&nbsp;           width: 80px;

&nbsp;           height: 80px;

&nbsp;           background: linear-gradient(45deg, #667eea, #764ba2);

&nbsp;           border-radius: 50%;

&nbsp;           display: flex;

&nbsp;           align-items: center;

&nbsp;           justify-content: center;

&nbsp;           font-size: 40px;

&nbsp;           color: white;

&nbsp;           margin: 0 auto 15px;

&nbsp;           box-shadow: 0 5px 15px rgba(102, 126, 234, 0.3);

&nbsp;       }



&nbsp;       .title {

&nbsp;           font-size: 28px;

&nbsp;           font-weight: bold;

&nbsp;           color: #333;

&nbsp;           margin-bottom: 10px;

&nbsp;       }



&nbsp;       .subtitle {

&nbsp;           color: #666;

&nbsp;           font-size: 16px;

&nbsp;       }



&nbsp;       .form-group {

&nbsp;           margin-bottom: 20px;

&nbsp;       }



&nbsp;       .form-group label {

&nbsp;           display: block;

&nbsp;           margin-bottom: 8px;

&nbsp;           color: #333;

&nbsp;           font-weight: 600;

&nbsp;           font-size: 14px;

&nbsp;       }



&nbsp;       .form-group input {

&nbsp;           width: 100%;

&nbsp;           padding: 15px;

&nbsp;           border: 2px solid #e1e5e9;

&nbsp;           border-radius: 10px;

&nbsp;           font-size: 16px;

&nbsp;           transition: all 0.3s ease;

&nbsp;           background: white;

&nbsp;       }



&nbsp;       .form-group input:focus {

&nbsp;           outline: none;

&nbsp;           border-color: #667eea;

&nbsp;           box-shadow: 0 0 0 3px rgba(102, 126, 234, 0.1);

&nbsp;       }



&nbsp;       .form-group input.error {

&nbsp;           border-color: #e74c3c;

&nbsp;       }



&nbsp;       .error-message {

&nbsp;           color: #e74c3c;

&nbsp;           font-size: 14px;

&nbsp;           margin-top: 5px;

&nbsp;           display: none;

&nbsp;       }



&nbsp;       .register-btn {

&nbsp;           width: 100%;

&nbsp;           padding: 15px;

&nbsp;           background: linear-gradient(45deg, #667eea, #764ba2);

&nbsp;           color: white;

&nbsp;           border: none;

&nbsp;           border-radius: 10px;

&nbsp;           font-size: 16px;

&nbsp;           font-weight: 600;

&nbsp;           cursor: pointer;

&nbsp;           transition: all 0.3s ease;

&nbsp;           margin-bottom: 20px;

&nbsp;       }



&nbsp;       .register-btn:hover {

&nbsp;           transform: translateY(-2px);

&nbsp;           box-shadow: 0 8px 25px rgba(102, 126, 234, 0.3);

&nbsp;       }



&nbsp;       .register-btn:disabled {

&nbsp;           opacity: 0.6;

&nbsp;           cursor: not-allowed;

&nbsp;           transform: none;

&nbsp;       }



&nbsp;       .divider {

&nbsp;           text-align: center;

&nbsp;           margin: 25px 0;

&nbsp;           position: relative;

&nbsp;       }



&nbsp;       .divider::before {

&nbsp;           content: '';

&nbsp;           position: absolute;

&nbsp;           top: 50%;

&nbsp;           left: 0;

&nbsp;           right: 0;

&nbsp;           height: 1px;

&nbsp;           background: #e1e5e9;

&nbsp;       }



&nbsp;       .divider span {

&nbsp;           background: white;

&nbsp;           padding: 0 15px;

&nbsp;           color: #666;

&nbsp;           font-size: 14px;

&nbsp;       }



&nbsp;       .links {

&nbsp;           text-align: center;

&nbsp;       }



&nbsp;       .links a {

&nbsp;           color: #667eea;

&nbsp;           text-decoration: none;

&nbsp;           font-size: 14px;

&nbsp;           transition: color 0.3s ease;

&nbsp;       }



&nbsp;       .links a:hover {

&nbsp;           color: #764ba2;

&nbsp;       }



&nbsp;       .alert {

&nbsp;           padding: 15px;

&nbsp;           border-radius: 10px;

&nbsp;           margin-bottom: 20px;

&nbsp;           font-size: 14px;

&nbsp;       }



&nbsp;       .alert-success {

&nbsp;           background: #d4edda;

&nbsp;           color: #155724;

&nbsp;           border: 1px solid #c3e6cb;

&nbsp;       }



&nbsp;       .alert-error {

&nbsp;           background: #f8d7da;

&nbsp;           color: #721c24;

&nbsp;           border: 1px solid #f5c6cb;

&nbsp;       }



&nbsp;       .back-link {

&nbsp;           position: absolute;

&nbsp;           top: 20px;

&nbsp;           left: 20px;

&nbsp;           color: white;

&nbsp;           text-decoration: none;

&nbsp;           font-size: 16px;

&nbsp;           display: flex;

&nbsp;           align-items: center;

&nbsp;           gap: 8px;

&nbsp;           transition: opacity 0.3s ease;

&nbsp;       }



&nbsp;       .back-link:hover {

&nbsp;           opacity: 0.8;

&nbsp;       }



&nbsp;       @keyframes fadeInUp {

&nbsp;           from {

&nbsp;               opacity: 0;

&nbsp;               transform: translateY(30px);

&nbsp;           }

&nbsp;           to {

&nbsp;               opacity: 1;

&nbsp;               transform: translateY(0);

&nbsp;           }

&nbsp;       }



&nbsp;       @media (max-width: 480px) {

&nbsp;           .register-container {

&nbsp;               padding: 30px 20px;

&nbsp;           }

&nbsp;           

&nbsp;           .title {

&nbsp;               font-size: 24px;

&nbsp;           }

&nbsp;       }

&nbsp;   </style>

</head>

<body>

&nbsp;   <a href="/" class="back-link">

&nbsp;       ← Back to Home

&nbsp;   </a>



&nbsp;   <div class="register-container">

&nbsp;       <div class="logo-section">

&nbsp;           <div class="logo">🧠</div>

&nbsp;           <h1 class="title">Create Account</h1>

&nbsp;           <p class="subtitle">Join our mental health community</p>

&nbsp;       </div>



&nbsp;       {% if message %}

&nbsp;       <div class="alert alert-{{ 'success' if 'success' in message else 'error' }}">

&nbsp;           {{ message }}

&nbsp;       </div>

&nbsp;       {% endif %}



&nbsp;       <form id="registerForm" method="POST" action="/register">

&nbsp;           <div class="form-group">

&nbsp;               <label for="username">Username</label>

&nbsp;               <input type="text" id="username" name="username" required>

&nbsp;               <div class="error-message" id="username-error"></div>

&nbsp;           </div>



&nbsp;           <div class="form-group">

&nbsp;               <label for="email">Email</label>

&nbsp;               <input type="email" id="email" name="email" required>

&nbsp;               <div class="error-message" id="email-error"></div>

&nbsp;           </div>



&nbsp;           <div class="form-group">

&nbsp;               <label for="password">Password</label>

&nbsp;               <input type="password" id="password" name="password" required>

&nbsp;               <div class="error-message" id="password-error"></div>

&nbsp;           </div>



&nbsp;           <div class="form-group">

&nbsp;               <label for="confirm\_password">Confirm Password</label>

&nbsp;               <input type="password" id="confirm\_password" name="confirm\_password" required>

&nbsp;               <div class="error-message" id="confirm-password-error"></div>

&nbsp;           </div>



&nbsp;           <button type="submit" class="register-btn" id="registerBtn">

&nbsp;               Create Account

&nbsp;           </button>

&nbsp;       </form>



&nbsp;       <div class="divider">

&nbsp;           <span>or</span>

&nbsp;       </div>



&nbsp;       <div class="links">

&nbsp;           <a href="/login">Already have an account? Sign in</a>

&nbsp;       </div>

&nbsp;   </div>



&nbsp;   <script>

&nbsp;       document.getElementById('registerForm').addEventListener('submit', function(e) {

&nbsp;           const username = document.getElementById('username').value.trim();

&nbsp;           const email = document.getElementById('email').value.trim();

&nbsp;           const password = document.getElementById('password').value;

&nbsp;           const confirmPassword = document.getElementById('confirm\_password').value;

&nbsp;           let isValid = true;



&nbsp;           // Reset error messages

&nbsp;           document.querySelectorAll('.error-message').forEach(el => el.style.display = 'none');

&nbsp;           document.querySelectorAll('input').forEach(el => el.classList.remove('error'));



&nbsp;           // Validate username

&nbsp;           if (!username) {

&nbsp;               document.getElementById('username-error').textContent = 'Username is required';

&nbsp;               document.getElementById('username-error').style.display = 'block';

&nbsp;               document.getElementById('username').classList.add('error');

&nbsp;               isValid = false;

&nbsp;           } else if (username.length < 3) {

&nbsp;               document.getElementById('username-error').textContent = 'Username must be at least 3 characters';

&nbsp;               document.getElementById('username-error').style.display = 'block';

&nbsp;               document.getElementById('username').classList.add('error');

&nbsp;               isValid = false;

&nbsp;           }



&nbsp;           // Validate email

&nbsp;           if (!email) {

&nbsp;               document.getElementById('email-error').textContent = 'Email is required';

&nbsp;               document.getElementById('email-error').style.display = 'block';

&nbsp;               document.getElementById('email').classList.add('error');

&nbsp;               isValid = false;

&nbsp;           } else if (!/^\[^\\s@]+@\[^\\s@]+\\.\[^\\s@]+$/.test(email)) {

&nbsp;               document.getElementById('email-error').textContent = 'Please enter a valid email address';

&nbsp;               document.getElementById('email-error').style.display = 'block';

&nbsp;               document.getElementById('email').classList.add('error');

&nbsp;               isValid = false;

&nbsp;           }



&nbsp;           // Validate password

&nbsp;           if (!password) {

&nbsp;               document.getElementById('password-error').textContent = 'Password is required';

&nbsp;               document.getElementById('password-error').style.display = 'block';

&nbsp;               document.getElementById('password').classList.add('error');

&nbsp;               isValid = false;

&nbsp;           } else if (password.length < 6) {

&nbsp;               document.getElementById('password-error').textContent = 'Password must be at least 6 characters';

&nbsp;               document.getElementById('password-error').style.display = 'block';

&nbsp;               document.getElementById('password').classList.add('error');

&nbsp;               isValid = false;

&nbsp;           }



&nbsp;           // Validate confirm password

&nbsp;           if (!confirmPassword) {

&nbsp;               document.getElementById('confirm-password-error').textContent = 'Please confirm your password';

&nbsp;               document.getElementById('confirm-password-error').style.display = 'block';

&nbsp;               document.getElementById('confirm\_password').classList.add('error');

&nbsp;               isValid = false;

&nbsp;           } else if (password !== confirmPassword) {

&nbsp;               document.getElementById('confirm-password-error').textContent = 'Passwords do not match';

&nbsp;               document.getElementById('confirm-password-error').style.display = 'block';

&nbsp;               document.getElementById('confirm\_password').classList.add('error');

&nbsp;               isValid = false;

&nbsp;           }



&nbsp;           if (!isValid) {

&nbsp;               e.preventDefault();

&nbsp;           } else {

&nbsp;               document.getElementById('registerBtn').disabled = true;

&nbsp;               document.getElementById('registerBtn').textContent = 'Creating Account...';

&nbsp;           }

&nbsp;       });

&nbsp;   </script>

</body>

</html>



database.sql



-- Create database

CREATE DATABASE IF NOT EXISTS mental\_health\_db;

USE mental\_health\_db;



-- Create users table

CREATE TABLE IF NOT EXISTS users (

&nbsp;   id INT AUTO\_INCREMENT PRIMARY KEY,

&nbsp;   username VARCHAR(50) UNIQUE NOT NULL,

&nbsp;   password VARCHAR(255) NOT NULL,

&nbsp;   email VARCHAR(100) UNIQUE NOT NULL,

&nbsp;   created\_at TIMESTAMP DEFAULT CURRENT\_TIMESTAMP,

&nbsp;   is\_active BOOLEAN DEFAULT TRUE

);



-- Insert sample user (password: admin123)

INSERT INTO users (username, password, email) VALUES 

('admin', 'admin123', 'admin@mentalhealth.com'),

('user1', 'password123', 'user1@example.com'),

('user2', 'password123', 'user2@example.com');



-- Create user\_sessions table for tracking login sessions

CREATE TABLE IF NOT EXISTS user\_sessions (

&nbsp;   id INT AUTO\_INCREMENT PRIMARY KEY,

&nbsp;   user\_id INT,

&nbsp;   session\_token VARCHAR(255) UNIQUE NOT NULL,

&nbsp;   created\_at TIMESTAMP DEFAULT CURRENT\_TIMESTAMP,

&nbsp;   expires\_at TIMESTAMP,

&nbsp;   FOREIGN KEY (user\_id) REFERENCES users(id) ON DELETE CASCADE

);





🚀 Enhancement Ideas for After Prediction Results
1. Detailed Analysis & Recommendations
Instead of just showing "requires/doesn't require treatment", provide:
Risk level assessment (Low/Medium/High)
Specific recommendations based on symptoms
Self-help resources and coping strategies
Professional help suggestions
2. Progress Tracking Dashboard
Allow users to track their mental health over time
Show trends and improvements
Compare multiple assessments
Generate progress reports

Allow users to track their mental health over time
Show trends and improvements
Compare multiple assessments
Generate progress reports
3. Resource Library & Support
Curated list of mental health resources
Crisis hotline information
Local therapist/psychiatrist finder
Educational content about mental health
4. Community Features
Anonymous support groups
Success stories and testimonials
Peer support system
Expert Q&A sessions
Let me implement some of these enhancements for you: