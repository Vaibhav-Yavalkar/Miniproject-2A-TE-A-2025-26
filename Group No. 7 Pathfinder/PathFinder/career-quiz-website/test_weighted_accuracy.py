"""
Test the accuracy of the 12th grade recommendation system
WITH the weighted scoring system (including stream, interests, skills, etc.)
"""

import pandas as pd
import numpy as np
from career_recommendation_12th import CareerRecommendation12th
from sklearn.model_selection import train_test_split
import os

class MockUserProfile:
    """Mock user profile for testing"""
    def __init__(self, row):
        self.stream = row['Stream']
        self.interests = row['interests']
        self.skills = row['skills']
        self.affordability = row['affordability']
        self.family_income = row['family_income']
        self.salary_expectation = row['salary_expectation']
        self.job_sector = row['job_sector']
        self.personality = row['personality']
        self.work_style = row['work_style']
        self.twelfth_percent = row['percentage']

def test_weighted_recommendations():
    """Test the complete weighted recommendation system"""
    print("=" * 80)
    print("12th GRADE WEIGHTED RECOMMENDATION SYSTEM - ACCURACY TEST")
    print("=" * 80)
    
    # Load dataset
    csv_path = os.path.join(os.path.dirname(__file__), '12th_data.csv')
    df = pd.read_csv(csv_path, header=0)
    
    print(f"\nDataset Information:")
    print(f"  Total samples: {len(df)}")
    print(f"  Unique careers: {df['career_path'].nunique()}")
    
    # Initialize recommendation system
    career_system = CareerRecommendation12th()
    career_system.train_model()
    
    # Split data for testing
    train_df, test_df = train_test_split(df, test_size=0.2, random_state=42, stratify=df['career_path'])
    
    print(f"\nTest set size: {len(test_df)}")
    
    # Test recommendations with weighted scoring
    correct_predictions = 0
    top3_correct = 0
    
    quiz_cols = [f'quiz_q{i}' for i in range(1, 20)]
    
    print("\nTesting weighted recommendations...")
    print("(This may take a moment...)\n")
    
    for idx, row in test_df.iterrows():
        # Get quiz answers
        answers = [row[col] for col in quiz_cols]
        
        # Create mock user profile with all attributes
        user_profile = MockUserProfile(row)
        
        # Get recommendations using weighted system
        try:
            recommendations = career_system.get_recommendations(answers, user_profile)
            
            if recommendations and len(recommendations) > 0:
                # Check if actual career is in top 1
                predicted_career = recommendations[0]['career']
                actual_career = row['career_path']
                
                if predicted_career.lower().strip() == actual_career.lower().strip():
                    correct_predictions += 1
                
                # Check if actual career is in top 3
                top3_careers = [rec['career'].lower().strip() for rec in recommendations[:3]]
                if actual_career.lower().strip() in top3_careers:
                    top3_correct += 1
        except Exception as e:
            print(f"Error processing row {idx}: {e}")
            continue
    
    # Calculate accuracies
    top1_accuracy = (correct_predictions / len(test_df)) * 100
    top3_accuracy = (top3_correct / len(test_df)) * 100
    
    print("=" * 80)
    print("RESULTS - WEIGHTED RECOMMENDATION SYSTEM")
    print("=" * 80)
    print(f"\n[RESULT] Top-1 Accuracy: {top1_accuracy:.2f}%")
    print(f"  (Correct career as #1 recommendation: {correct_predictions}/{len(test_df)})")
    print(f"\n[RESULT] Top-3 Accuracy: {top3_accuracy:.2f}%")
    print(f"  (Correct career in top 3 recommendations: {top3_correct}/{len(test_df)})")
    
    # Stream-wise accuracy
    print("\n" + "=" * 80)
    print("STREAM-WISE ACCURACY (Top-1)")
    print("=" * 80)
    
    for stream in test_df['Stream'].unique():
        stream_df = test_df[test_df['Stream'] == stream]
        stream_correct = 0
        
        for idx, row in stream_df.iterrows():
            answers = [row[col] for col in quiz_cols]
            user_profile = MockUserProfile(row)
            
            try:
                recommendations = career_system.get_recommendations(answers, user_profile)
                if recommendations and len(recommendations) > 0:
                    if recommendations[0]['career'].lower().strip() == row['career_path'].lower().strip():
                        stream_correct += 1
            except:
                continue
        
        stream_accuracy = (stream_correct / len(stream_df)) * 100 if len(stream_df) > 0 else 0
        print(f"  {stream}: {stream_accuracy:.1f}% (n={len(stream_df)})")
    
    # Personality-wise accuracy
    print("\n" + "=" * 80)
    print("PERSONALITY-WISE ACCURACY (Top-1)")
    print("=" * 80)
    
    for personality in test_df['personality'].unique():
        pers_df = test_df[test_df['personality'] == personality]
        pers_correct = 0
        
        for idx, row in pers_df.iterrows():
            answers = [row[col] for col in quiz_cols]
            user_profile = MockUserProfile(row)
            
            try:
                recommendations = career_system.get_recommendations(answers, user_profile)
                if recommendations and len(recommendations) > 0:
                    if recommendations[0]['career'].lower().strip() == row['career_path'].lower().strip():
                        pers_correct += 1
            except:
                continue
        
        pers_accuracy = (pers_correct / len(pers_df)) * 100 if len(pers_df) > 0 else 0
        print(f"  {personality}: {pers_accuracy:.1f}% (n={len(pers_df)})")
    
    print("\n" + "=" * 80)
    print("COMPARISON")
    print("=" * 80)
    print(f"\nBase Random Forest (Quiz only):     ~11%")
    print(f"Weighted System (All factors):      {top1_accuracy:.2f}%")
    print(f"Improvement:                         +{top1_accuracy - 11:.2f}%")
    print(f"\nTop-3 Accuracy:                      {top3_accuracy:.2f}%")
    
    print("\n" + "=" * 80)
    print("WEIGHTED SCORING BREAKDOWN")
    print("=" * 80)
    print("""
The weighted system considers:
  • Quiz answers (40%) - Base Random Forest predictions
  • Stream matching (15%) - PCM/PCB/Commerce/Arts alignment
  • Interests (10%) - Technology/Science/Business/Arts match
  • Skills (10%) - Programming/Communication/etc. match
  • Affordability (5%) - Education cost considerations
  • Family Income (5%) - Financial background match
  • Salary Expectation (5%) - Career earning potential
  • Job Sector (5%) - Private/Government preference
  • Personality (5%) - Introvert/Extrovert/Ambivert fit
  • Work Style (5%) - Analytical/Creative/Collaborative match
    """)
    
    print("=" * 80)
    print("TEST COMPLETE")
    print("=" * 80)

if __name__ == '__main__':
    test_weighted_recommendations()
