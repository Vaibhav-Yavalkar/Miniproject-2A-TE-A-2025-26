
from flask import Flask, render_template, request, redirect, url_for, session, jsonify, flash
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
import os
import json
from functools import wraps
from models import db, User, QuizResult, Career
from datetime import datetime
from config import config

# Import modular recommendation systems
from career_recommendation_10th import CareerRecommendation10th, QUIZ_QUESTIONS_10TH
from career_recommendation_12th import CareerRecommendation12th, QUIZ_QUESTIONS_12TH
from enhanced_chatbot import enhanced_chatbot as career_chatbot
from job_insights import job_insights_service

# Create Flask app
app = Flask(__name__)

# Load configuration
config_name = os.environ.get('FLASK_ENV', 'development')
app.config.from_object(config[config_name])

# Initialize database
db.init_app(app)

# Create tables (only if they don't exist)
with app.app_context():
    try:
        db.create_all()
        print("[OK] Database tables created successfully")
    except Exception as e:
        print(f"[WARNING] Database setup warning: {e}")
        print("Please run 'python setup_database.py' to set up the database")

# Authentication decorator
def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated_function

# Initialize recommendation systems
career_system_10th = CareerRecommendation10th()
career_system_12th = CareerRecommendation12th()

# Train the 12th grade model
try:
    career_system_12th.train_model()
    print("[OK] Both 10th and 12th grade recommendation systems are ready!")
except Exception as e:
    print(f"[WARNING] 12th grade model training failed: {e}")
    print("10th grade system remains fully functional")

# Use quiz questions from modules
quiz_questions_10th = QUIZ_QUESTIONS_10TH

# Use quiz questions from the updated modular system
quiz_questions_12th = QUIZ_QUESTIONS_12TH

# Legacy quiz questions for backward compatibility
quiz_questions = [
    {"q": "How strong are your linguistic skills?", "options": ["A) Excellent", "B) Good", "C) Average", "D) Poor"]},
    {"q": "How strong are your musical skills?", "options": ["A) Excellent", "B) Good", "C) Average", "D) Poor"]},
    {"q": "How strong are your bodily-kinesthetic skills?", "options": ["A) Excellent", "B) Good", "C) Average", "D) Poor"]},
    {"q": "How strong are your logical-mathematical skills?", "options": ["A) Excellent", "B) Good", "C) Average", "D) Poor"]},
    {"q": "How strong are your spatial-visualization skills?", "options": ["A) Excellent", "B) Good", "C) Average", "D) Poor"]},
    {"q": "How strong are your interpersonal skills?", "options": ["A) Excellent", "B) Good", "C) Average", "D) Poor"]},
    {"q": "How strong are your intrapersonal skills?", "options": ["A) Excellent", "B) Good", "C) Average", "D) Poor"]},
    {"q": "How strong are your naturalist skills?", "options": ["A) Excellent", "B) Good", "C) Average", "D) Poor"]}
]

# Note: 10th grade model is now handled by career_system_10th
# 12th grade model will be trained when quiz questions are provided

# Load career mapping
def load_career_mapping():
    with open('career_mapping.json', 'r') as f:
        return json.load(f)

career_mapping = load_career_mapping()

# Enhanced career recommendation function using modular systems
def get_career_recommendations(answers, quiz_type, user_profile):
    """Get career recommendations using the appropriate modular system"""
    if quiz_type == 'after_10th':
        return career_system_10th.get_recommendations(answers, user_profile)
    elif quiz_type == 'after_12th':
        if career_system_12th.is_trained:
            return career_system_12th.get_recommendations(answers, user_profile)
        else:
            # Return a message that 12th grade system is not ready yet
            return [{
                'career': '12th Grade System Not Ready',
                'match_score': 0,
                'required_skills': 'Please provide quiz questions to activate 12th grade recommendations',
                'career_interests': 'System Setup Required'
            }]
    else:
        return []


# Authentication routes
@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        name = request.form.get('name')
        email = request.form.get('email')
        password = request.form.get('password')
        confirm_password = request.form.get('confirm_password')
        
        # Validation
        if not all([name, email, password, confirm_password]):
            flash('All fields are required', 'error')
            return render_template('register.html')
        
        if password != confirm_password:
            flash('Passwords do not match', 'error')
            return render_template('register.html')
        
        if len(password) < 8:
            flash('Password must be at least 8 characters long', 'error')
            return render_template('register.html')
        
        if '@' not in email or '.' not in email.split('@')[1]:
            flash('Please enter a valid email address', 'error')
            return render_template('register.html')
        
        # Check if user already exists
        if User.query.filter_by(email=email).first():
            flash('Email already registered', 'error')
            return render_template('register.html')
        
        # Create new user
        user = User(name=name, email=email)
        user.set_password(password)
        
        try:
            db.session.add(user)
            db.session.commit()
            session['user_id'] = user.id
            flash('Registration successful! Please complete your profile to get personalized career recommendations.', 'success')
            return redirect(url_for('profile'))
        except Exception as e:
            db.session.rollback()
            flash('Registration failed. Please try again.', 'error')
            return render_template('register.html')
    
    return render_template('register.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form.get('email')
        password = request.form.get('password')
        
        if not all([email, password]):
            flash('Email and password are required', 'error')
            return render_template('login.html')
        
        user = User.query.filter_by(email=email).first()
        
        if user and user.check_password(password):
            session['user_id'] = user.id
            flash('Login successful!', 'success')
            
            # Check if profile is complete, redirect to profile if not
            if not user.is_profile_complete():
                flash('Please complete your profile to get personalized career recommendations.', 'info')
                return redirect(url_for('profile'))
            
            return redirect(url_for('home'))
        else:
            flash('Invalid email or password', 'error')
            return render_template('login.html')
    
    return render_template('login.html')

@app.route('/logout')
def logout():
    session.pop('user_id', None)
    flash('You have been logged out', 'info')
    return redirect(url_for('home'))

@app.route('/')
def home():
    user = None
    profile_incomplete = False
    if 'user_id' in session:
        user = User.query.get(session['user_id'])
        if user and not user.is_profile_complete():
            profile_incomplete = True
    return render_template('home.html', user=user, profile_incomplete=profile_incomplete)

@app.route('/profile', methods=['GET', 'POST'])
@login_required
def profile():
    user = User.query.get(session['user_id'])
    
    # Available options from 10th grade dataset
    available_interests_10th = [
        'Science', 'Technology & Engineering', 'Arts & Creative', 
        'Business & Finance', 'Language and Education', 'Public Service', 'Miscellaneous'
    ]
    
    available_skills_10th = [
        'Analytical Thinking', 'Research', 'Data Interpretation', 'Problem Solving',
        'Technical Proficiency', 'System Analysis', 'Coding', 'Troubleshooting',
        'Creativity', 'Visual Communication', 'Performance', 'Design',
        'Communication', 'Pedagogy', 'Writing', 'Public Speaking',
        'Financial Literacy', 'Strategy', 'Negotiation', 'Management',
        'Leadership', 'Crisis Management', 'Discipline', 'Community Engagement',
        'Legal Reasoning', 'Administration', 'Organizational Skills'
    ]
    
    # Available options from 12th grade dataset
    available_interests_12th = [
        'Technology', 'Science', 'Business', 'Arts', 'Engineering'
    ]
    
    available_skills_12th = [
        'Programming', 'Research Skills', 'Communication', 'Leadership', 
        'Medical Knowledge', 'Creativity', 'Technical Skills'
    ]
    
    # Always show both 10th and 12th grade options in profile
    # Users can select from both sets as they might be transitioning or exploring both levels
    
    if request.method == 'POST':
        # Validation for required fields
        errors = []
        warnings = []
        
        # Basic validation
        name = request.form.get('name', '').strip()
        if not name:
            errors.append('Name is required')
        
        tenth_percent_str = request.form.get('tenth_percent', '').strip()
        if not tenth_percent_str:
            errors.append('10th grade percentage is required')
        
        # Academic validation
        try:
            tenth_percent = float(tenth_percent_str) if tenth_percent_str else 0
            if tenth_percent < 0 or tenth_percent > 100:
                errors.append('10th grade percentage must be between 0 and 100')
            elif tenth_percent < 36:
                warnings.append('⚠️ Academic Alert: With less than 36% in 10th grade, you should focus on clearing your 10th grade first or consider reappearing for better opportunities.')
        except ValueError:
            errors.append('10th grade percentage must be a valid number')
            tenth_percent = 0
        
        twelfth_percent = None
        twelfth_percent_str = request.form.get('twelfth_percent', '').strip()
        if twelfth_percent_str:
            try:
                twelfth_percent = float(twelfth_percent_str)
                if twelfth_percent < 0 or twelfth_percent > 100:
                    errors.append('12th grade percentage must be between 0 and 100')
                elif twelfth_percent < 36:
                    warnings.append('⚠️ Academic Alert: With less than 36% in 12th grade, you should focus on clearing your 12th grade first or consider reappearing for better opportunities.')
            except ValueError:
                errors.append('12th grade percentage must be a valid number')
                twelfth_percent = None
        
        # Get separate 10th and 12th grade selections
        selected_interests_10th = request.form.getlist('interests_10th')
        selected_skills_10th = request.form.getlist('skills_10th')
        selected_interests_12th = request.form.getlist('interests_12th')
        selected_skills_12th = request.form.getlist('skills_12th')
        
        # Validation: User must select at least one set of interests/skills
        if not selected_interests_10th and not selected_interests_12th:
            errors.append('Please select at least one interest area from either 10th or 12th grade options')
        if not selected_skills_10th and not selected_skills_12th:
            errors.append('Please select at least one skill from either 10th or 12th grade options')
        
        # Show errors first, then warnings
        if errors:
            for error in errors:
                flash(error, 'error')
        if warnings:
            for warning in warnings:
                flash(warning, 'warning')
        
        if errors:
            return render_template('profile.html', 
                                 user=user, 
                                 quiz_results=[],
                                 available_interests_10th=available_interests_10th,
                                 available_skills_10th=available_skills_10th,
                                 available_interests_12th=available_interests_12th,
                                 available_skills_12th=available_skills_12th)
        
        # Update user profile with validated data
        user.name = name  # Use the validated name
        user.phone = request.form.get('phone', user.phone)
        user.dob = datetime.strptime(request.form.get('dob'), '%Y-%m-%d').date() if request.form.get('dob') else user.dob
        user.tenth_percent = tenth_percent
        user.twelfth_percent = twelfth_percent
        user.family_income = request.form.get('family_income', user.family_income)
        
        # Store interests and skills with level prefixes for clarity
        all_interests = []
        all_skills = []
        
        if selected_interests_10th:
            all_interests.extend([f"10th:{interest}" for interest in selected_interests_10th])
        if selected_interests_12th:
            all_interests.extend([f"12th:{interest}" for interest in selected_interests_12th])
        if selected_skills_10th:
            all_skills.extend([f"10th:{skill}" for skill in selected_skills_10th])
        if selected_skills_12th:
            all_skills.extend([f"12th:{skill}" for skill in selected_skills_12th])
        
        user.interests = ', '.join(all_interests) if all_interests else user.interests
        user.skills = ', '.join(all_skills) if all_skills else user.skills
        
        # Check if profile is now complete and update the flag
        if user.is_profile_complete():
            user.profile_completed = True
        
        try:
            db.session.commit()
            flash('Profile updated successfully!', 'success')
            # Show warnings again after successful update
            if warnings:
                for warning in warnings:
                    flash(warning, 'warning')
        except Exception as e:
            db.session.rollback()
            flash('Failed to update profile', 'error')
        
        if user.profile_completed:
            flash('Your profile is now complete! You can now take career quizzes.', 'success')
        
        return redirect(url_for('profile'))
    
    # Get quiz history
    quiz_results = QuizResult.query.filter_by(user_id=user.id).order_by(QuizResult.created_at.desc()).all()
    # Deserialize results JSON for each quiz result
    for result in quiz_results:
        try:
            result.results = json.loads(result.results)
        except Exception:
            pass
    
    return render_template('profile.html', 
                         user=user, 
                         quiz_results=quiz_results,
                         available_interests_10th=available_interests_10th,
                         available_skills_10th=available_skills_10th,
                         available_interests_12th=available_interests_12th,
                         available_skills_12th=available_skills_12th)

@app.route('/quiz_selection')
@login_required
def quiz_selection():
    """Show quiz type selection page"""
    return render_template('quiz_selection.html')

@app.route('/quiz_profile_check/<quiz_type>')
@login_required
def quiz_profile_check(quiz_type):
    """Check if user has required profile data for the selected quiz type"""
    if quiz_type not in ['after_10th', 'after_12th']:
        flash('Invalid quiz type', 'error')
        return redirect(url_for('quiz_selection'))
    
    user = User.query.get(session['user_id'])
    
    # Check required fields based on quiz type
    if quiz_type == 'after_10th':
        # For 10th quiz: need 10th percentage, interests, skills
        if not user.tenth_percent or not user.interests or not user.skills:
            return render_template('quiz_profile_10th.html', user=user)
    else:  # after_12th
        # For 12th quiz: need all fields
        required_fields = [
            user.tenth_percent, user.twelfth_percent, user.stream,
            user.interests, user.skills, user.affordability,
            user.family_income, user.salary_expectation,
            user.job_sector, user.personality, user.work_style
        ]
        if not all(field is not None and str(field).strip() for field in required_fields):
            return render_template('quiz_profile_12th.html', user=user)
    
    # Profile is complete, redirect to quiz
    return redirect(url_for('quiz', quiz_type=quiz_type))

@app.route('/save_quiz_profile/<quiz_type>', methods=['POST'])
@login_required
def save_quiz_profile(quiz_type):
    """Save profile data required for the quiz"""
    if quiz_type not in ['after_10th', 'after_12th']:
        flash('Invalid quiz type', 'error')
        return redirect(url_for('quiz_selection'))
    
    user = User.query.get(session['user_id'])
    
    try:
        # Common fields for both quiz types
        user.tenth_percent = float(request.form.get('tenth_percent'))
        user.interests = request.form.get('interests')
        user.skills = request.form.get('skills')
        
        # Additional fields for 12th quiz
        if quiz_type == 'after_12th':
            user.twelfth_percent = float(request.form.get('twelfth_percent'))
            user.stream = request.form.get('stream')
            user.affordability = request.form.get('affordability')
            user.family_income = request.form.get('family_income')
            user.salary_expectation = request.form.get('salary_expectation')
            user.job_sector = request.form.get('job_sector')
            user.personality = request.form.get('personality')
            user.work_style = request.form.get('work_style')
        
        db.session.commit()
        flash('Profile updated successfully!', 'success')
        return redirect(url_for('quiz', quiz_type=quiz_type))
    
    except Exception as e:
        db.session.rollback()
        flash(f'Error saving profile: {str(e)}', 'error')
        return redirect(url_for('quiz_profile_check', quiz_type=quiz_type))

@app.route('/quiz/<quiz_type>')
@login_required
def quiz(quiz_type):
    if quiz_type not in ['after_10th', 'after_12th']:
        flash('Invalid quiz type', 'error')
        return redirect(url_for('home'))
    
    # Check if user profile is complete before allowing quiz access
    user = User.query.get(session['user_id'])
    if not user.is_profile_complete():
        flash('Please complete your profile first to get personalized career recommendations.', 'warning')
        return redirect(url_for('profile'))
    
    # Academic eligibility checks
    if quiz_type == 'after_10th':
        if not user.tenth_percent or user.tenth_percent < 36:
            flash('⚠️ Academic Requirement: You need at least 36% in 10th grade to explore career options. Please focus on clearing your 10th grade first or retake if needed.', 'error')
            return redirect(url_for('home'))
    elif quiz_type == 'after_12th':
        if not user.twelfth_percent or user.twelfth_percent < 36:
            flash('⚠️ Academic Requirement: You need at least 36% in 12th grade to explore career options. Please focus on clearing your 12th grade first or retake if needed.', 'error')
            return redirect(url_for('home'))
    
    questions = quiz_questions_10th if quiz_type == 'after_10th' else quiz_questions_12th
    return render_template('quiz.html', quiz_questions=questions, quiz_type=quiz_type)

@app.route('/results', methods=['POST'])
@login_required
def results():
    quiz_type = request.form.get('quiz_type')
    
    # Validate quiz type
    if quiz_type not in ['after_10th', 'after_12th']:
        flash('Invalid quiz type', 'error')
        return redirect(url_for('home'))
    
    # Get user profile
    user = User.query.get(session['user_id'])
    
    # Re-check academic eligibility
    if quiz_type == 'after_10th':
        if not user.tenth_percent or user.tenth_percent < 36:
            flash('⚠️ Academic Requirement: You need at least 36% in 10th grade to get career recommendations.', 'error')
            return redirect(url_for('home'))
    elif quiz_type == 'after_12th':
        if not user.twelfth_percent or user.twelfth_percent < 36:
            flash('⚠️ Academic Requirement: You need at least 36% in 12th grade to get career recommendations.', 'error')
            return redirect(url_for('home'))
    
    # Determine number of questions dynamically based on quiz type
    questions = quiz_questions_10th if quiz_type == 'after_10th' else quiz_questions_12th
    num_questions = len(questions)
    answers = [request.form.get(f'q{i}') for i in range(num_questions)]
    
    if not all(answers):
        flash('Please answer all questions', 'error')
        return redirect(url_for('quiz', quiz_type=quiz_type))
    
    # Get career recommendations using Random Forest with weighted preferences
    try:
        results = get_career_recommendations(answers, quiz_type, user)
        if not results or (len(results) == 1 and 'System Not Ready' in results[0].get('career', '')):
            flash('Career recommendation system is currently unavailable. Please try again later.', 'error')
            return redirect(url_for('home'))
    except Exception as e:
        flash('An error occurred while generating recommendations. Please try again.', 'error')
        print(f"Error in career recommendations: {e}")
        return redirect(url_for('home'))
    
    # Add motivational message for low performers
    motivational_message = ""
    if quiz_type == 'after_12th' and user.twelfth_percent and user.twelfth_percent < 60:
        motivational_message = "Don't worry about your current marks! Many successful people started with similar scores. Consider diploma courses, skill-based training, or alternative pathways to achieve your career goals."
    elif quiz_type == 'after_10th' and user.tenth_percent and user.tenth_percent < 60:
        motivational_message = "Your 10th marks don't define your future! Focus on developing practical skills, consider ITI courses, or explore vocational training programs that match your interests."
    
    # Save quiz result to database
    quiz_result = QuizResult(
        user_id=user.id,
        quiz_type=quiz_type,
        answers=json.dumps(answers),
        results=json.dumps(results)
    )
    
    try:
        db.session.add(quiz_result)
        db.session.commit()
    except Exception as e:
        db.session.rollback()
        flash('Failed to save quiz result', 'error')
    
    return render_template('results.html', results=results, quiz_type=quiz_type, motivational_message=motivational_message)

@app.route('/skills/<career_name>')
@login_required
def skills(career_name):
    # Get comprehensive skills data from job insights
    try:
        job_insights = job_insights_service.get_job_insights(career_name)
        skills_in_demand = job_insights.get('skills_in_demand', [])
    except:
        skills_in_demand = []
    
    # Try to get additional skills from career systems
    career_skills = []
    try:
        career_data = career_system_10th.get_career_skills(career_name)
        if career_data and 'required_skills' in career_data:
            if isinstance(career_data['required_skills'], str):
                career_skills = [skill.strip() for skill in career_data['required_skills'].split(',')]
            else:
                career_skills = career_data['required_skills']
    except (IndexError, KeyError):
        try:
            if career_system_12th.is_trained:
                career_data = career_system_12th.get_career_skills(career_name)
                if career_data and 'required_skills' in career_data:
                    if isinstance(career_data['required_skills'], str):
                        career_skills = [skill.strip() for skill in career_data['required_skills'].split(',')]
                    else:
                        career_skills = career_data['required_skills']
        except (IndexError, KeyError):
            pass
    
    # Combine and organize skills
    all_skills = list(set(skills_in_demand + career_skills))
    
    # Split skills into basic and advanced
    if len(all_skills) > 6:
        # First 6 skills as basic, rest as advanced
        basic_skills = all_skills[:6]
        recommended_skills = all_skills[6:]
    else:
        # All skills as basic if 6 or fewer
        basic_skills = all_skills
        recommended_skills = []
    
    # Fallback if no skills found
    if not basic_skills:
        basic_skills = ['Communication', 'Problem Solving', 'Time Management', 'Teamwork', 'Adaptability', 'Critical Thinking']
        recommended_skills = ['Leadership', 'Project Management', 'Industry Knowledge', 'Technical Expertise']
    
    # Prepare skills data for template
    skills_data = {
        'basic_skills': basic_skills,
        'recommended_skills': recommended_skills,
        'sources': {
            'free': [
                'Khan Academy', 'NPTEL', 'YouTube Educational Channels', 
                'MIT OpenCourseWare', 'Coursera Audit Mode', 'edX Free Courses',
                'FreeCodeCamp', 'Codecademy Free Tier'
            ],
            'paid': [
                'Coursera Certificates', 'Udemy Courses', 'LinkedIn Learning', 
                'edX Verified Certificates', 'Skillshare', 'Pluralsight',
                'MasterClass', 'Udacity Nanodegrees'
            ]
        }
    }
    
    return render_template('skills.html', career_name=career_name, skills_data=skills_data)

@app.route('/about')
def about():
    return render_template('about.html')

# Chatbot API route - removed duplicate, using the enhanced version below

# Job Insights API Routes
@app.route('/api/job-insights/<job_title>')
def get_job_insights(job_title):
    """Get comprehensive job insights for a specific job title."""
    try:
        location = request.args.get('location', 'India')
        insights = job_insights_service.get_job_insights(job_title, location)
        
        return jsonify({
            'success': True,
            'data': insights
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': 'Failed to fetch job insights'
        }), 500

@app.route('/api/job-insights/multiple', methods=['POST'])
def get_multiple_job_insights():
    """Get job insights for multiple job titles."""
    try:
        data = request.get_json()
        job_titles = data.get('job_titles', [])
        location = data.get('location', 'India')
        
        if not job_titles:
            return jsonify({
                'success': False,
                'error': 'No job titles provided'
            }), 400
        
        insights = job_insights_service.get_multiple_job_insights(job_titles, location)
        
        return jsonify({
            'success': True,
            'data': insights
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': 'Failed to fetch job insights'
        }), 500

@app.route('/api/salary-comparison', methods=['POST'])
def salary_comparison():
    """Compare salaries across multiple job titles."""
    try:
        data = request.get_json()
        job_titles = data.get('job_titles', [])
        
        if not job_titles:
            return jsonify({
                'success': False,
                'error': 'No job titles provided'
            }), 400
        
        comparison_data = []
        for job_title in job_titles:
            insights = job_insights_service.get_job_insights(job_title)
            salary_info = insights['salary_info']
            
            comparison_data.append({
                'job_title': job_title,
                'avg_salary': salary_info['avg_salary'],
                'min_salary': salary_info['min_salary'],
                'max_salary': salary_info['max_salary'],
                'formatted_range': salary_info['formatted']['range'],
                'growth_rate': insights['market_trends']['growth']
            })
        
        # Sort by average salary
        comparison_data.sort(key=lambda x: x['avg_salary'], reverse=True)
        
        return jsonify({
            'success': True,
            'data': {
                'comparison': comparison_data,
                'highest_paying': comparison_data[0] if comparison_data else None,
                'fastest_growing': max(comparison_data, key=lambda x: x['growth_rate']) if comparison_data else None
            }
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': 'Failed to generate salary comparison'
        }), 500

@app.route('/api/chat', methods=['POST'])
def chat():
    """Handle chatbot conversations"""
    try:
        data = request.get_json()
        message = data.get('message', '').strip()
        
        if not message:
            return jsonify({
                'response': 'Please ask me something! I can help with career guidance, quiz information, skills development, and more. 🤔'
            })
        
        # Get user context if logged in
        user_context = None
        if 'user_id' in session:
            user = User.query.get(session['user_id'])
            if user:
                user_context = {
                    'name': user.name,
                    'tenth_percent': user.tenth_percent,
                    'twelfth_percent': user.twelfth_percent,
                    'interests': user.interests,
                    'skills': user.skills,
                    'family_income': user.family_income
                }
        
        # Get response from chatbot
        response = career_chatbot.get_response(message, user_context)
        
        return jsonify({
            'response': response,
            'timestamp': datetime.now().isoformat()
        })
        
    except Exception as e:
        print(f"Chatbot error: {e}")
        return jsonify({
            'response': '🤖 **I apologize for the technical difficulty!**\n\nI\'m experiencing some issues right now, but I\'m still here to help! \n\n💡 **In the meantime, you can:**\n• Take our career quiz for AI-powered recommendations\n• Browse career options in your profile\n• Explore skills development resources\n\nPlease try asking your question again, or refresh the page if the problem persists. 🔄'
        }), 200  # Return 200 to avoid frontend errors

if __name__ == '__main__':
    app.run(debug=True)
