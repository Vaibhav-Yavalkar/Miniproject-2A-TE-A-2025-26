# Mental Health Prediction System with Authentication

A Flask-based web application that uses machine learning to predict mental health conditions with user authentication and MySQL database integration.

## Features

- 🧠 **AI-Powered Prediction**: Advanced machine learning model for mental health assessment
- 🔐 **User Authentication**: Secure login/registration system with MySQL database
- 🔑 **Password Recovery**: Forgot password functionality with secure token-based reset
- 🎨 **Modern UI**: Beautiful, responsive design with gradient backgrounds
- 📊 **Form Validation**: Client-side and server-side validation
- 🔒 **Session Management**: Secure session handling with token-based authentication
- 📱 **Mobile Responsive**: Works perfectly on all devices
- 🗄️ **Database Setup**: Easy database creation and management scripts

## Prerequisites

- Python 3.7 or higher
- MySQL Server 8.0 or higher
- pip (Python package installer)

## Installation

### 1. Clone the Repository
```bash
git clone <repository-url>
cd Mental-Health-Prediction-main/ML_Project/data/Flask
```

### 2. Install Python Dependencies
```bash
pip install -r requirements.txt
```

### 3. Set Up MySQL Database

#### Option A: Using the Database Setup Script (Recommended)
```bash
# Run the automated database setup script
python setup_database.py
```

This script will:
- Test database connectivity
- Create the database if it doesn't exist
- Create all necessary tables
- Insert default users (admin and demo)

#### Option B: Using MySQL Command Line
```sql
-- Connect to MySQL as root
mysql -u root -p

-- Create database
CREATE DATABASE mental_health_db;
USE mental_health_db;

-- Run the database setup script
source database.sql;
```

#### Option C: Using MySQL Workbench
1. Open MySQL Workbench
2. Connect to your MySQL server
3. Create a new database named `mental_health_db`
4. Run the SQL commands from `database.sql`

### 4. Configure Database Connection

Edit `config.py` and update the database credentials:

```python
class Config:
    SECRET_KEY = 'your-secret-key-here'
    MYSQL_HOST = 'localhost'
    MYSQL_USER = 'root'
    MYSQL_PASSWORD = 'your_mysql_password'
    MYSQL_DB = 'mental_health_db'
    MYSQL_CURSORCLASS = 'DictCursor'
```

### 5. Run the Application
```bash
python app.py
```

The application will be available at: `http://127.0.0.1:5000`

## Usage

### Default Login Credentials
- **Admin User**:
  - Username: `admin`
  - Password: `admin123`
  - Email: `admin@mentalhealth.com`

- **Demo User**:
  - Username: `demo`
  - Password: `demo123`
  - Email: `demo@mentalhealth.com`

### Application Flow

1. **Logo Page** (`/`): Welcome page with branding and navigation
2. **Login** (`/login`): User authentication
3. **Register** (`/register`): New user registration
4. **Forgot Password** (`/forgot_password`): Password recovery
5. **Reset Password** (`/reset_password/<token>`): Password reset with token
6. **Home** (`/home`): Main application page (requires login)
7. **Prediction Form** (`/pred`): Mental health assessment form
8. **Results** (`/out`): Prediction results display

### Features

#### Authentication System
- Secure password hashing using SHA-256
- Session management with token-based authentication
- User registration with email validation
- Password confirmation during registration
- **Password Recovery System**:
  - Secure token-based password reset
  - Time-limited reset tokens (1 hour expiry)
  - Email-based recovery process
  - One-time use tokens for security

#### Mental Health Prediction
- 22 different parameters for comprehensive assessment
- Real-time form validation
- Machine learning model integration
- Detailed prediction results

#### Security Features
- SQL injection prevention using parameterized queries
- Password hashing
- Session token management
- Input validation and sanitization

## Database Schema

### Users Table
```sql
CREATE TABLE users (
    id INT AUTO_INCREMENT PRIMARY KEY,
    username VARCHAR(50) UNIQUE NOT NULL,
    password VARCHAR(255) NOT NULL,
    email VARCHAR(100) UNIQUE NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    is_active BOOLEAN DEFAULT TRUE
);
```

### User Sessions Table
```sql
CREATE TABLE user_sessions (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT,
    session_token VARCHAR(255) UNIQUE NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    expires_at TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
);
```

### Password Reset Tokens Table
```sql
CREATE TABLE password_reset_tokens (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT,
    token VARCHAR(255) UNIQUE NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    expires_at TIMESTAMP,
    used BOOLEAN DEFAULT FALSE,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
);
```

## File Structure

```
Flask/
├── app.py                 # Main Flask application
├── config.py             # Database configuration
├── database.sql          # Database setup script
├── setup_database.py     # Automated database setup script
├── requirements.txt      # Python dependencies
├── README.md            # This file
├── model.pkl            # Trained ML model
├── feature_values.pkl   # Feature transformer
├── label_encoder.pkl    # Label encoder
├── templates/           # HTML templates
│   ├── logo.html        # Welcome/logo page
│   ├── login.html       # Login page
│   ├── register.html    # Registration page
│   ├── forgot_password.html  # Password recovery page
│   ├── reset_password.html   # Password reset page
│   ├── home.html        # Main application page
│   ├── index.html       # Prediction form
│   └── output.html      # Results page
└── static/              # Static assets
    └── images/          # Images and logos
```

## Troubleshooting

### Common Issues

1. **Database Connection Error**
   - Verify MySQL server is running
   - Check database credentials in `config.py`
   - Ensure database `mental_health_db` exists

2. **ModuleNotFoundError**
   - Install dependencies: `pip install -r requirements.txt`
   - Check Python version (3.7+ required)

3. **Template Not Found**
   - Ensure you're running the app from the correct directory
   - Verify all template files exist in `templates/` folder

4. **ML Model Loading Error**
   - Check if `model.pkl` and `feature_values.pkl` exist
   - Verify scikit-learn version compatibility

### Error Messages

- **"Database connection failed"**: Check MySQL configuration
- **"Invalid username or password"**: Verify login credentials
- **"Username already exists"**: Choose a different username
- **"ML model not loaded"**: Check model files and dependencies

## Security Considerations

- Change default admin password after first login
- Use strong passwords for MySQL database
- Keep dependencies updated
- Consider using environment variables for sensitive data
- Implement HTTPS in production

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Test thoroughly
5. Submit a pull request

## License

This project is licensed under the MIT License.

## Support

For support and questions:
- Check the troubleshooting section
- Review the error logs
- Ensure all prerequisites are met
- Verify database connectivity

---

**Note**: This application is for educational and research purposes. For actual mental health diagnosis, always consult with qualified healthcare professionals.
