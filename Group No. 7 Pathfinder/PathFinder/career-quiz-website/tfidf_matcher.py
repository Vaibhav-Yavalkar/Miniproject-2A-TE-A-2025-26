"""
TF-IDF Based Matching for Interests and Skills
Improves matching accuracy over simple substring matching
"""

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
import numpy as np
import pandas as pd

class TFIDFMatcher:
    """TF-IDF based semantic matching for interests and skills"""
    
    def __init__(self):
        self.interests_vectorizer = TfidfVectorizer(
            lowercase=True,
            stop_words='english',
            ngram_range=(1, 2),  # Unigrams and bigrams
            max_features=100
        )
        self.skills_vectorizer = TfidfVectorizer(
            lowercase=True,
            stop_words='english',
            ngram_range=(1, 2),
            max_features=100
        )
        self.interests_fitted = False
        self.skills_fitted = False
        
    def fit_interests(self, career_interests_list):
        """
        Fit the interests vectorizer on all career interests
        
        Args:
            career_interests_list: List of interest strings from all careers
        """
        # Filter out empty or None values
        valid_interests = [str(interest) for interest in career_interests_list if interest]
        
        if len(valid_interests) > 0:
            self.interests_vectorizer.fit(valid_interests)
            self.interests_fitted = True
            print(f"[OK] TF-IDF Interests vectorizer fitted on {len(valid_interests)} careers")
        else:
            print("[WARNING] No valid interests data to fit")
    
    def fit_skills(self, career_skills_list):
        """
        Fit the skills vectorizer on all career skills
        
        Args:
            career_skills_list: List of skill strings from all careers
        """
        # Filter out empty or None values
        valid_skills = [str(skill) for skill in career_skills_list if skill]
        
        if len(valid_skills) > 0:
            self.skills_vectorizer.fit(valid_skills)
            self.skills_fitted = True
            print(f"[OK] TF-IDF Skills vectorizer fitted on {len(valid_skills)} careers")
        else:
            print("[WARNING] No valid skills data to fit")
    
    def match_interests(self, user_interests, career_interests):
        """
        Calculate similarity between user interests and career interests
        
        Args:
            user_interests: User's interest string
            career_interests: Career's interest string
            
        Returns:
            Similarity score (0-100)
        """
        if not self.interests_fitted:
            # Fallback to simple matching if not fitted
            return self._simple_match(user_interests, career_interests)
        
        try:
            # Transform both to TF-IDF vectors
            user_vec = self.interests_vectorizer.transform([str(user_interests)])
            career_vec = self.interests_vectorizer.transform([str(career_interests)])
            
            # Calculate cosine similarity
            similarity = cosine_similarity(user_vec, career_vec)[0][0]
            
            # Convert to 0-100 scale
            return similarity * 100
        except:
            # Fallback to simple matching on error
            return self._simple_match(user_interests, career_interests)
    
    def match_skills(self, user_skills, career_skills):
        """
        Calculate similarity between user skills and career skills
        
        Args:
            user_skills: User's skills string
            career_skills: Career's skills string
            
        Returns:
            Similarity score (0-100)
        """
        if not self.skills_fitted:
            # Fallback to simple matching if not fitted
            return self._simple_match(user_skills, career_skills)
        
        try:
            # Transform both to TF-IDF vectors
            user_vec = self.skills_vectorizer.transform([str(user_skills)])
            career_vec = self.skills_vectorizer.transform([str(career_skills)])
            
            # Calculate cosine similarity
            similarity = cosine_similarity(user_vec, career_vec)[0][0]
            
            # Convert to 0-100 scale
            return similarity * 100
        except:
            # Fallback to simple matching on error
            return self._simple_match(user_skills, career_skills)
    
    def _simple_match(self, user_text, career_text):
        """
        Fallback simple substring matching
        
        Args:
            user_text: User's text
            career_text: Career's text
            
        Returns:
            Match score (0-100)
        """
        user_text = str(user_text).lower()
        career_text = str(career_text).lower()
        
        if user_text in career_text or career_text in user_text:
            return 100
        elif any(word in career_text for word in user_text.split()):
            return 75
        else:
            return 0


class TFIDFCareerMatcher:
    """Enhanced career matcher using TF-IDF"""
    
    def __init__(self, df):
        """
        Initialize with career dataset
        
        Args:
            df: DataFrame with career data including interests and skills columns
        """
        self.df = df
        self.matcher = TFIDFMatcher()
        
        # Fit vectorizers on all career data
        if 'interests' in df.columns:
            self.matcher.fit_interests(df['interests'].tolist())
        
        if 'skills' in df.columns:
            self.matcher.fit_skills(df['skills'].tolist())
    
    def calculate_interest_score(self, user_interests, career_interests):
        """Calculate interest match score using TF-IDF"""
        return self.matcher.match_interests(user_interests, career_interests)
    
    def calculate_skill_score(self, user_skills, career_skills):
        """Calculate skill match score using TF-IDF"""
        return self.matcher.match_skills(user_skills, career_skills)
    
    def get_top_matches(self, user_interests, user_skills, top_n=10):
        """
        Get top career matches based on interests and skills
        
        Args:
            user_interests: User's interests
            user_skills: User's skills
            top_n: Number of top matches to return
            
        Returns:
            List of (career_name, combined_score) tuples
        """
        matches = []
        
        for idx, row in self.df.iterrows():
            career_name = row.get('career_path', row.get('Job profession', 'Unknown'))
            career_interests = row.get('interests', '')
            career_skills = row.get('skills', '')
            
            # Calculate scores
            interest_score = self.calculate_interest_score(user_interests, career_interests)
            skill_score = self.calculate_skill_score(user_skills, career_skills)
            
            # Combined score (50% interests, 50% skills)
            combined_score = 0.5 * interest_score + 0.5 * skill_score
            
            matches.append((career_name, combined_score, interest_score, skill_score))
        
        # Sort by combined score
        matches.sort(key=lambda x: x[1], reverse=True)
        
        return matches[:top_n]


# Example usage
if __name__ == '__main__':
    import os
    
    print("=" * 80)
    print("TF-IDF MATCHER TEST")
    print("=" * 80)
    
    # Test with 12th grade data
    csv_path = os.path.join(os.path.dirname(__file__), '12th_data.csv')
    df = pd.read_csv(csv_path, header=0)
    
    print(f"\nLoaded dataset: {len(df)} careers")
    
    # Initialize matcher
    matcher = TFIDFCareerMatcher(df)
    
    # Test case
    user_interests = "Technology, Artificial Intelligence, Machine Learning"
    user_skills = "Programming, Python, Data Analysis, Problem Solving"
    
    print(f"\nUser Interests: {user_interests}")
    print(f"User Skills: {user_skills}")
    print("\nTop 10 Matches:")
    print("-" * 80)
    
    matches = matcher.get_top_matches(user_interests, user_skills, top_n=10)
    
    for i, (career, combined, interest_score, skill_score) in enumerate(matches, 1):
        print(f"{i}. {career}")
        print(f"   Combined: {combined:.1f}% | Interests: {interest_score:.1f}% | Skills: {skill_score:.1f}%")
        print()
    
    print("=" * 80)
    print("TEST COMPLETE")
    print("=" * 80)
