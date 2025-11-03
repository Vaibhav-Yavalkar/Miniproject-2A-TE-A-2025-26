"""
Career Recommendation System for 12th Grade Students
Uses Random Forest algorithm with 12th grade specific dataset and questions
Enhanced with TF-IDF matching for interests and skills
"""

import pandas as pd
from sklearn.ensemble import RandomForestClassifier
import os
import json
import numpy as np
from tfidf_matcher import TFIDFCareerMatcher

class CareerRecommendation12th:
    def __init__(self):
        # Load the real 12th grade dataset
        csv_path = os.path.join(os.path.dirname(__file__), '12th_data.csv')
        self.df = pd.read_csv(csv_path, header=0)
        
        # Define quiz columns (quiz_q1 to quiz_q19)
        self.quiz_cols = [f'quiz_q{i}' for i in range(1, 20)]
        self.career_col = 'career_path'
        self.is_trained = False
        
        # Initialize TF-IDF matcher
        try:
            self.tfidf_matcher = TFIDFCareerMatcher(self.df)
            self.use_tfidf = True
            print(f"[OK] TF-IDF matcher initialized successfully")
        except Exception as e:
            print(f"[WARNING] TF-IDF matcher initialization failed: {e}")
            print("[INFO] Falling back to simple string matching")
            self.use_tfidf = False
        
        print(f"[OK] Loaded 12th Grade dataset with {len(self.df)} samples and {len(self.quiz_cols)} quiz features")
    
    def get_unique_careers(self):
        """Get list of unique careers from the dataset"""
        return sorted(self.df[self.career_col].unique())
    
    def get_career_skills(self, career_name):
        """Get skills for a specific career from the dataset"""
        try:
            career_data = self.df[self.df[self.career_col] == career_name].iloc[0]
            career_skills_str = str(career_data['skills'])
            career_interests = str(career_data['interests'])
            
            # Parse skills from dataset
            required_skills = [skill.strip() for skill in career_skills_str.split(',')]
            
            return {
                'required_skills': required_skills,
                'career_interests': career_interests,
                'stream': str(career_data['Stream']),
                'job_sector': str(career_data['job_sector']),
                'sources': {
                    'free': ['Khan Academy', 'NPTEL', 'YouTube Educational Channels', 'MIT OpenCourseWare', 'Coursera Audit Mode'],
                    'paid': ['Coursera Certificates', 'Udemy Courses', 'LinkedIn Learning', 'edX Verified Certificates', 'Skillshare']
                }
            }
        except (IndexError, KeyError):
            # Fallback if career not found in dataset
            return {
                'required_skills': ['Communication', 'Problem Solving', 'Time Management', 'Teamwork'],
                'career_interests': 'General',
                'stream': 'Any',
                'job_sector': 'Various',
                'sources': {
                    'free': ['Khan Academy', 'NPTEL', 'YouTube', 'Open Educational Resources'],
                    'paid': ['Coursera', 'Udemy', 'LinkedIn Learning', 'Professional Courses']
                }
            }
    
    def train_model(self):
        """Train the Random Forest model using the loaded dataset"""
        # Prepare features (encode A=0, B=1, C=2, D=3)
        X = self.df[self.quiz_cols].copy()
        for col in self.quiz_cols:
            X[col] = X[col].map({'A': 0, 'B': 1, 'C': 2, 'D': 3})
        
        y = self.df[self.career_col]
        
        # Train Random Forest
        self.rf = RandomForestClassifier(n_estimators=150, random_state=42, max_depth=15)
        self.rf.fit(X, y)
        self.is_trained = True
        
        print("[OK] 12th Grade Career Recommendation Model trained successfully")
        print(f"[OK] Model trained on {len(self.get_unique_careers())} unique career paths")
    
    def get_recommendations(self, answers, user_profile=None):
        """
        Get career recommendations using weighted scoring system:
        - Quiz: 40%
        - Stream: 15%
        - Interests: 10%
        - Skills: 10%
        - Affordability: 5%
        - Family Income: 5%
        - Salary Expectation: 5%
        - Job Sector: 5%
        - Personality: 5%
        - Work Style: 5%
        """
        if not self.is_trained:
            raise ValueError("Model not trained. Call train_model() first.")
        
        # Encode answers (A=0, B=1, C=2, D=3)
        encoded = [(ord(a.upper()) - ord('A')) if a and a.upper() in 'ABCD' else 0 for a in answers]
        
        # Ensure we have the right number of features
        if len(encoded) != len(self.quiz_cols):
            # Pad or trim to match expected features
            if len(encoded) < len(self.quiz_cols):
                encoded.extend([0] * (len(self.quiz_cols) - len(encoded)))
            else:
                encoded = encoded[:len(self.quiz_cols)]
        
        # Get Random Forest predictions
        probs = self.rf.predict_proba([encoded])[0]
        careers = self.rf.classes_
        
        # Create weighted match scores
        match_scores = []
        for idx, career in enumerate(careers):
            # Get career data from dataset
            career_data = self.df[self.df[self.career_col] == career].iloc[0]
            
            # 1. Quiz score from Random Forest (40% weight)
            quiz_score = probs[idx] * 100
            
            # 2. Stream matching (15% weight)
            stream_score = 0
            if user_profile and hasattr(user_profile, 'stream'):
                career_stream = str(career_data['Stream']).lower()
                user_stream = str(user_profile.stream).lower()
                if user_stream in career_stream or career_stream in user_stream:
                    stream_score = 100
                elif any(word in career_stream for word in user_stream.split()):
                    stream_score = 75
            
            # 3. Interests matching (10% weight) - Using TF-IDF
            interests_score = 0
            if user_profile and hasattr(user_profile, 'interests') and user_profile.interests:
                career_interests = str(career_data['interests'])
                user_interests = str(user_profile.interests)
                
                if self.use_tfidf:
                    # Use TF-IDF for semantic matching
                    interests_score = self.tfidf_matcher.calculate_interest_score(
                        user_interests, career_interests
                    )
                else:
                    # Fallback to simple matching
                    career_interests_lower = career_interests.lower()
                    user_interests_lower = user_interests.lower()
                    
                    if user_interests_lower in career_interests_lower or career_interests_lower in user_interests_lower:
                        interests_score = 100
                    elif any(word in career_interests_lower for word in user_interests_lower.split()):
                        interests_score = 75
                    elif any(keyword in career_interests_lower for keyword in ['technology', 'science', 'business', 'arts'] if keyword in user_interests_lower):
                        interests_score = 60
            
            # 4. Skills matching (10% weight) - Using TF-IDF
            skills_score = 0
            if user_profile and hasattr(user_profile, 'skills') and user_profile.skills:
                career_skills = str(career_data['skills'])
                user_skills = str(user_profile.skills)
                
                if self.use_tfidf:
                    # Use TF-IDF for semantic matching
                    skills_score = self.tfidf_matcher.calculate_skill_score(
                        user_skills, career_skills
                    )
                else:
                    # Fallback to simple matching
                    career_skills_lower = career_skills.lower()
                    user_skills_lower = user_skills.lower()
                    
                    user_skill_list = [skill.strip() for skill in user_skills_lower.split(',')]
                    career_skill_list = [skill.strip() for skill in career_skills_lower.split(',')]
                    
                    matches = 0
                    for user_skill in user_skill_list:
                        for career_skill in career_skill_list:
                            if user_skill in career_skill or career_skill in user_skill:
                                matches += 1
                                break
                    
                    if matches > 0:
                        skills_score = min(100, (matches / len(user_skill_list)) * 100)
            
            # 5. Marks/Academic Performance (2% weight)
            marks_score = 0
            if user_profile and hasattr(user_profile, 'twelfth_percent') and user_profile.twelfth_percent:
                marks = user_profile.twelfth_percent
                if marks >= 90:
                    marks_score = 100
                elif marks >= 80:
                    marks_score = 85
                elif marks >= 70:
                    marks_score = 70
                elif marks >= 60:
                    marks_score = 55
                else:
                    marks_score = 40
            
            # 6. Affordability matching (2% weight)
            affordability_score = 0
            if user_profile and hasattr(user_profile, 'affordability'):
                career_affordability = str(career_data['affordability']).lower()
                user_affordability = str(user_profile.affordability).lower()
                if user_affordability == career_affordability:
                    affordability_score = 100
                elif 'high' in user_affordability and 'medium' in career_affordability:
                    affordability_score = 75
                elif 'medium' in user_affordability and ('high' in career_affordability or 'low' in career_affordability):
                    affordability_score = 60
            
            # 7. Family Income matching (2% weight)
            income_score = 0
            if user_profile and hasattr(user_profile, 'family_income') and user_profile.family_income:
                try:
                    user_income = float(user_profile.family_income)
                    career_income = float(career_data['family_income'])
                    income_diff = abs(user_income - career_income) / max(user_income, career_income)
                    income_score = max(0, 100 - (income_diff * 100))
                except (ValueError, TypeError):
                    income_score = 50  # Default score if conversion fails
            
            # 8. Job Sector matching (2% weight)
            sector_score = 0
            if user_profile and hasattr(user_profile, 'job_sector'):
                career_sector = str(career_data['job_sector']).lower()
                user_sector = str(user_profile.job_sector).lower()
                if user_sector == career_sector:
                    sector_score = 100
                elif 'both' in career_sector or 'any' in user_sector:
                    sector_score = 80
            
            # 9. Personality matching (2% weight)
            personality_score = 0
            if user_profile and hasattr(user_profile, 'personality'):
                career_personality = str(career_data['personality']).lower()
                user_personality = str(user_profile.personality).lower()
                if user_personality == career_personality:
                    personality_score = 100
                elif 'ambivert' in career_personality or 'ambivert' in user_personality:
                    personality_score = 75
            
            # 10. Work Style matching (2% weight)
            work_style_score = 0
            if user_profile and hasattr(user_profile, 'work_style'):
                career_work_style = str(career_data['work_style']).lower()
                user_work_style = str(user_profile.work_style).lower()
                if user_work_style == career_work_style:
                    work_style_score = 100
                elif any(word in career_work_style for word in user_work_style.split()):
                    work_style_score = 75
            
            # Calculate weighted final score (total = 100%)
            final_score = (
                0.40 * quiz_score +           # 40% - Quiz answers
                0.15 * stream_score +          # 15% - Stream matching
                0.10 * interests_score +       # 10% - Interests matching
                0.10 * skills_score +          # 10% - Skills matching
                0.05 * affordability_score +   # 5% - Affordability
                0.05 * income_score +          # 5% - Family income
                0.05 * marks_score +           # 5% - Salary expectation (reusing marks_score)
                0.05 * sector_score +          # 5% - Job sector
                0.05 * personality_score +     # 5% - Personality
                0.05 * work_style_score        # 5% - Work style
            )
            
            match_scores.append((career, round(final_score, 2)))
        
        # Get top 3 matches
        top_matches = sorted(match_scores, key=lambda x: -x[1])[:3]
        
        # Format results with data from the dataset
        results = []
        for career, score in top_matches:
            # Get career data from dataset
            career_data = self.df[self.df[self.career_col] == career].iloc[0]
            
            results.append({
                'career': career,
                'match_score': score,
                'required_skills': str(career_data['skills']),
                'career_interests': str(career_data['interests']),
                'stream': str(career_data['Stream']),
                'job_sector': str(career_data['job_sector']),
                'personality_fit': str(career_data['personality']),
                'work_style': str(career_data['work_style'])
            })
        
        return results
    
# Quiz questions for 12th grade career aptitude assessment
QUIZ_QUESTIONS_12TH = [
    # Phase 1: Core Stream Selection (Q1-Q3)
    {"q": "Primary Passion: Which subject area excites you most for continuous, deep learning?", 
     "options": ["A) Technology (Coding, Systems)", "B) Science (Research, Natural World)", "C) Business (Finance, Markets)", "D) Arts (Expression, Design, Culture)"], 
     "section": "core_stream"},
    
    {"q": "Core Skill Preference: You would prefer your workday to center around:", 
     "options": ["A) Applying logic and algorithms to fix complex systems.", "B) Conducting detailed analysis and experimentation to discover new knowledge.", "C) Negotiating deals and managing people/budgets.", "D) Creating original designs or compelling narratives."], 
     "section": "core_stream"},
    
    {"q": "Problem Solving: When faced with a complex issue, your instinct is to:", 
     "options": ["A) Break it down into technical components and code a solution.", "B) Hypothesize and test potential causes through investigation.", "C) Strategize a financial or operational plan to overcome it.", "D) Communicate the challenge in a relatable, persuasive way."], 
     "section": "core_stream"},
    
    # Phase 2: Personality & Work Style (Q4-Q9)
    {"q": "Social Energy: After an intensive project, you feel recharged by:", 
     "options": ["A) Spending time alone on a quiet, focused task.", "B) Working collaboratively in a small, dedicated team.", "C) Networking at a large event or meeting new people.", "D) Presenting your work to an appreciative audience."], 
     "section": "personality"},
    
    {"q": "Decision Making: You rely primarily on:", 
     "options": ["A) Pure, objective data and mathematical proof.", "B) A balance of data, strategy, and team input.", "C) Intuition and a sense of innovation.", "D) Established procedures and proven methods."], 
     "section": "personality"},
    
    {"q": "Work Pace: Do you prefer tasks that are:", 
     "options": ["A) Structured and require methodical, deep focus.", "B) Dynamic and involve constant coordination of various resources.", "C) Open-ended and allow for high innovation and creative input.", "D) Repetitive but guarantee high-quality, precise output."], 
     "section": "work_style"},
    
    {"q": "Conflict Approach: When conflict arises, you tend to:", 
     "options": ["A) Detach and analyze the situation logically before speaking.", "B) Facilitate a structured discussion to find a compromise.", "C) Take charge and make the necessary decision to move forward.", "D) Focus on the emotional impact and personal relationships."], 
     "section": "personality"},
    
    {"q": "Project Role: In a group project, you naturally gravitate towards the role of:", 
     "options": ["A) The Architect/Coder who builds the core mechanism.", "B) The Researcher/Expert who provides the deep knowledge.", "C) The Manager/Strategist who directs the team and timeline.", "D) The Communicator/Designer who ensures the presentation is polished."], 
     "section": "work_style"},
    
    {"q": "Ultimate Goal: Your greatest career motivation is:", 
     "options": ["A) Mastering a highly specialized, technical skill.", "B) Contributing significantly to public health or scientific knowledge.", "C) Achieving a senior management or executive position.", "D) Creating something beautiful, expressive, or meaningful."], 
     "section": "personality"},
    
    # Phase 3: Financial & Sector Preference (Q10-Q13)
    {"q": "Risk Tolerance: You view taking financial risks as:", 
     "options": ["A) Something to avoid through careful, conservative planning.", "B) Necessary for high returns and rapid personal growth.", "C) Best delegated to professional financial advisors.", "D) Unimportant compared to job satisfaction and mission."], 
     "section": "financial"},
    
    {"q": "Income Trajectory: Which salary structure is most appealing?", 
     "options": ["A) High starting salary with potential for rapid private sector growth.", "B) Stable, reliable income with strong government benefits and pension.", "C) Salary tied directly to performance/commission/sales targets.", "D) Salary that allows for flexible work/travel and supports a simple life."], 
     "section": "financial"},
    
    {"q": "Job Security: Which matters most in a career decision?", 
     "options": ["A) High innovation and working on cutting-edge problems.", "B) Maximum long-term job security and serving the public good.", "C) Rapid promotion potential and high industry status.", "D) Flexible hours and the freedom to work from anywhere."], 
     "section": "sector"},
    
    {"q": "Wealth: Your vision of success involves:", 
     "options": ["A) Building a successful, globally competitive business.", "B) Contributing to public policy and national development.", "C) Investing strategically and managing a large portfolio.", "D) Earning enough to fund a passion project or creative venture."], 
     "section": "financial"},
    
    # Phase 4: Domain Specialization (Q14-Q19)
    {"q": "Technical Focus: Would you rather spend most of your day:", 
     "options": ["A) Interpreting and cleaning large sets of data.", "B) Managing and developing the skills of other employees.", "C) Designing and refining a product's aesthetic or usability.", "D) Negotiating contracts and closing deals."], 
     "section": "specialization"},
    
    {"q": "Physicality: Which work environment do you prefer?", 
     "options": ["A) Strictly mental work in a controlled, indoor office environment.", "B) Work that requires periodic physical activity or fieldwork.", "C) Work that involves structured, face-to-face interaction with the public.", "D) Work that allows for outdoor activity or environmental focus."], 
     "section": "specialization"},
    
    {"q": "Application Focus: You want your work to mainly influence:", 
     "options": ["A) Technological advancement (AI, Cybersecurity).", "B) Human health and biological sciences.", "C) Market efficiency and global trade.", "D) Cultural heritage and artistic trends."], 
     "section": "specialization"},
    
    {"q": "Innovation: You prefer a field where change is:", 
     "options": ["A) Extremely rapid and disruptive (e.g., Tech).", "B) Slow, methodical, and driven by long-term research (e.g., Academia/Research).", "C) Moderate, focusing on improving established systems (e.g., Banking/HR).", "D) Determined by social trends and public sentiment (e.g., Media/Arts)."], 
     "section": "specialization"},
    
    {"q": "Scale of Impact: Would you rather solve a problem for:", 
     "options": ["A) A large, global technology audience.", "B) Your immediate local community or a single organization.", "C) A specific, niche industry (e.g., luxury goods, specialized law).", "D) The general public through broad media or education."], 
     "section": "specialization"},
    
    {"q": "Specialization: Your ideal role is:", 
     "options": ["A) Being a generalist who connects different departments.", "B) Being a specialist with unique, deep knowledge.", "C) Being a strategist who determines the overall direction.", "D) Being a creative visionary who defines the next trend."], 
     "section": "specialization"}
]
