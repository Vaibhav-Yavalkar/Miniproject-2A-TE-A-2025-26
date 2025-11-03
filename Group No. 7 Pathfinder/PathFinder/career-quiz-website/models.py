from flask_sqlalchemy import SQLAlchemy
from datetime import datetime
import bcrypt
import jwt
from datetime import datetime, timedelta
import os

db = SQLAlchemy()

class User(db.Model):
    __tablename__ = 'users'
    
    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(128), nullable=False)
    phone = db.Column(db.String(20), nullable=True)
    dob = db.Column(db.Date, nullable=True)
    tenth_percent = db.Column(db.Float, nullable=True)
    twelfth_percent = db.Column(db.Float, nullable=True)
    stream = db.Column(db.String(100), nullable=True)
    family_income = db.Column(db.String(50), nullable=True)
    interests = db.Column(db.Text, nullable=True)
    skills = db.Column(db.Text, nullable=True)
    affordability = db.Column(db.String(50), nullable=True)
    salary_expectation = db.Column(db.String(50), nullable=True)
    job_sector = db.Column(db.String(50), nullable=True)
    personality = db.Column(db.String(50), nullable=True)
    work_style = db.Column(db.String(50), nullable=True)
    profile_completed = db.Column(db.Boolean, default=False, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)
    
    # Relationships
    quiz_results = db.relationship('QuizResult', backref='user', lazy=True, cascade='all, delete-orphan')
    
    def set_password(self, password):
        """Hash and set password"""
        self.password_hash = bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')
    
    def check_password(self, password):
        """Check if provided password matches hash"""
        return bcrypt.checkpw(password.encode('utf-8'), self.password_hash.encode('utf-8'))
    
    def generate_token(self):
        """Generate JWT token for user"""
        payload = {
            'user_id': self.id,
            'exp': datetime.utcnow() + timedelta(days=7)
        }
        return jwt.encode(payload, os.getenv('JWT_SECRET_KEY', 'your-secret-key'), algorithm='HS256')
    
    @staticmethod
    def verify_token(token):
        """Verify JWT token and return user"""
        try:
            payload = jwt.decode(token, os.getenv('JWT_SECRET_KEY', 'your-secret-key'), algorithms=['HS256'])
            return User.query.get(payload['user_id'])
        except:
            return None
    
    def is_profile_complete(self):
        """Check if user profile has essential information"""
        required_fields = [
            self.phone,
            self.dob,
            self.tenth_percent,
            self.interests,
            self.skills
        ]
        return all(field is not None and str(field).strip() for field in required_fields)

class QuizResult(db.Model):
    __tablename__ = 'quiz_results'
    
    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False, index=True)
    quiz_type = db.Column(db.String(20), nullable=False)  # 'after_10th' or 'after_12th'
    answers = db.Column(db.Text, nullable=False)  # JSON string of answers
    results = db.Column(db.Text, nullable=False)  # JSON string of career recommendations
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    
    def __repr__(self):
        return f'<QuizResult {self.id} - {self.quiz_type}>'

class Career(db.Model):
    __tablename__ = 'careers'
    
    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    name = db.Column(db.String(100), nullable=False, unique=True)
    category = db.Column(db.String(50), nullable=False)  # 'after_10th' or 'after_12th'
    stream = db.Column(db.String(50), nullable=True)  # 'PCM', 'PCB', 'Commerce', 'Arts'
    description = db.Column(db.Text, nullable=True)
    min_percentage = db.Column(db.Float, nullable=True)
    skills_required = db.Column(db.Text, nullable=True)  # JSON string of skills
    learning_sources = db.Column(db.Text, nullable=True)  # JSON string of learning resources
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)
    
    def __repr__(self):
        return f'<Career {self.name}>'
