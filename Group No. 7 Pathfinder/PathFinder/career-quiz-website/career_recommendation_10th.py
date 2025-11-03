"""
Career Recommendation System for 10th Grade Students
Uses Random Forest algorithm with the existing dataset
"""

import pandas as pd
from sklearn.ensemble import RandomForestClassifier
import os
import json

class CareerRecommendation10th:
    def __init__(self):
        # Load and preprocess dataset for 10th quiz
        csv_path = os.path.join(os.path.dirname(__file__), '10th_prediction_with_skills.csv')
        self.df = pd.read_csv(csv_path, header=0, dtype=str)
        
        # Strip spaces from column names
        self.df.columns = [col.strip() for col in self.df.columns]
        
        # Define quiz columns and career column
        self.quiz_cols = ['Linguistic', 'Musical', 'Bodily', 'Logical - Mathematical', 
                         'Spatial-Visualization', 'Interpersonal', 'Intrapersonal', 'Naturalist']
        self.career_col = 'Job profession'
        
        # Train the model
        self._train_model()
    
    def _encode_answers(self, row):
        """Encode answers (A=0, B=1, C=2, D=3)"""
        encoded = []
        for q in self.quiz_cols:
            val = str(row[q]).strip().upper()
            if val in ['A', 'B', 'C', 'D']:
                encoded.append(ord(val) - ord('A'))
            elif val.isdigit():
                # Map numbers to 0-3 (A-D) if possible, else default to 0
                num = int(val)
                encoded.append(num % 4)
            else:
                encoded.append(0)
        return encoded
    
    def _train_model(self):
        """Train the Random Forest model"""
        X = self.df.apply(self._encode_answers, axis=1, result_type='expand')
        y = self.df[self.career_col].astype(str).str.strip()
        
        # Train Random Forest
        self.rf = RandomForestClassifier(n_estimators=100, random_state=42)
        self.rf.fit(X, y)
        
        print("[OK] 10th Grade Career Recommendation Model trained successfully")
    
    def get_recommendations(self, answers, user_profile=None):
        """
        Get career recommendations using Random Forest with weighted preferences:
        - Quiz: 50%
        - Interests: 25% 
        - Skills: 25%
        """
        # Encode answers (A=0, B=1, C=2, D=3)
        encoded = [(ord(a.upper()) - ord('A')) if a else 0 for a in answers]
        
        # The model is trained on 8 features in the order of quiz_cols.
        # If more answers are provided, slice to 8.
        # If fewer are provided, pad with zeros.
        feature_len = len(self.quiz_cols)
        if len(encoded) >= feature_len:
            model_features = encoded[:feature_len]
        else:
            model_features = encoded + [0] * (feature_len - len(encoded))
        
        # Get Random Forest predictions
        probs = self.rf.predict_proba([model_features])[0]
        careers = self.rf.classes_
        
        match_scores = []
        for idx, career in enumerate(careers):
            # Quiz score from Random Forest (50% weight)
            quiz_score = probs[idx] * 100
            
            # Get career data from dataset
            career_data = self.df[self.df[self.career_col] == career].iloc[0]
            career_interests = str(career_data['Interests']).lower()
            career_skills = str(career_data['Skills']).lower()
            
            # Interests matching (25% weight)
            interests_score = 0
            if user_profile and hasattr(user_profile, 'interests') and user_profile.interests:
                user_interests = user_profile.interests.lower()
                if user_interests in career_interests or career_interests in user_interests:
                    interests_score = 100
                # Partial match for similar interests
                elif any(word in career_interests for word in user_interests.split()):
                    interests_score = 75
            
            # Skills matching (25% weight)
            skills_score = 0
            if user_profile and hasattr(user_profile, 'skills') and user_profile.skills:
                user_skills = user_profile.skills.lower()
                # Check for exact skill matches
                user_skill_list = [skill.strip() for skill in user_skills.split(',')]
                career_skill_list = [skill.strip() for skill in career_skills.split(',')]
                
                matches = 0
                for user_skill in user_skill_list:
                    for career_skill in career_skill_list:
                        if user_skill in career_skill or career_skill in user_skill:
                            matches += 1
                            break
                
                if matches > 0:
                    skills_score = min(100, (matches / len(user_skill_list)) * 100)
            
            # Calculate weighted match score (Quiz: 50%, Interests: 25%, Skills: 25%)
            match_score = 0.50 * quiz_score + 0.25 * interests_score + 0.25 * skills_score
            match_scores.append((career, round(match_score, 2)))
        
        # Get top 3 matches
        top_matches = sorted(match_scores, key=lambda x: -x[1])[:3]
        
        # Format results with skills from dataset
        results = []
        for career, score in top_matches:
            career_data = self.df[self.df[self.career_col] == career].iloc[0]
            skills = str(career_data['Skills'])
            interests = str(career_data['Interests'])
            
            results.append({
                'career': career,
                'match_score': score,
                'required_skills': skills,
                'career_interests': interests
            })
        
        return results
    
    def get_career_skills(self, career_name):
        """Get skills for a specific career from the dataset"""
        try:
            career_data = self.df[self.df[self.career_col] == career_name].iloc[0]
            career_skills_str = str(career_data['Skills'])
            career_interests = str(career_data['Interests'])
            
            # Parse skills from dataset
            required_skills = [skill.strip() for skill in career_skills_str.split(',')]
            
            return {
                'required_skills': required_skills,
                'career_interests': career_interests,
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
                'sources': {
                    'free': ['Khan Academy', 'NPTEL', 'YouTube', 'Open Educational Resources'],
                    'paid': ['Coursera', 'Udemy', 'LinkedIn Learning', 'Professional Courses']
                }
            }

# Quiz questions for After 10th (aligned with dataset columns)
QUIZ_QUESTIONS_10TH = [
    {"q": "Rate your Linguistic ability (reading, writing, languages)", "options": ["A) Excellent", "B) Good", "C) Average", "D) Poor"], "section": "linguistic"},
    {"q": "Rate your Musical ability (rhythm, melody, instruments)", "options": ["A) Excellent", "B) Good", "C) Average", "D) Poor"], "section": "musical"},
    {"q": "Rate your Bodily-Kinesthetic ability (sports, hands-on tasks)", "options": ["A) Excellent", "B) Good", "C) Average", "D) Poor"], "section": "bodily"},
    {"q": "Rate your Logical-Mathematical ability (reasoning, numbers)", "options": ["A) Excellent", "B) Good", "C) Average", "D) Poor"], "section": "logical_mathematical"},
    {"q": "Rate your Spatial-Visualization ability (design, imagination)", "options": ["A) Excellent", "B) Good", "C) Average", "D) Poor"], "section": "spatial_visualization"},
    {"q": "Rate your Interpersonal ability (teamwork, communication)", "options": ["A) Excellent", "B) Good", "C) Average", "D) Poor"], "section": "interpersonal"},
    {"q": "Rate your Intrapersonal ability (self-awareness, reflection)", "options": ["A) Excellent", "B) Good", "C) Average", "D) Poor"], "section": "intrapersonal"},
    {"q": "Rate your Naturalist ability (nature, environment, observation)", "options": ["A) Excellent", "B) Good", "C) Average", "D) Poor"], "section": "naturalist"}
]
