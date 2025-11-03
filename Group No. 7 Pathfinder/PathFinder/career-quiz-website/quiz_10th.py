# Quiz questions for After 10th (based on Dataset Project 404.csv columns)
# Quiz questions for After 10th (20 questions, 5 sections)
quiz_questions_10th = [
    {"q": "Linguistic\nI enjoy expressing my thoughts through words.", "options": ["A: Always – I love reading/writing/speaking.", "B: Often – I write or speak when needed.", "C: Sometimes – I can, but not my first choice.", "D: Rarely – I don’t enjoy using words much."]},
    {"q": "Musical\nI can easily remember rhythms or tunes.", "options": ["A: Always – music sticks in my head.", "B: Often – I recall songs quickly.", "C: Sometimes – I need repetition.", "D: Rarely – I forget tunes quickly."]},
    {"q": "Bodily–Kinesthetic\nI learn best when I use my hands or move around.", "options": ["A: Always – I need hands-on activity.", "B: Often – I like to move while learning.", "C: Sometimes – I don’t mind.", "D: Rarely – I prefer sitting still."]},
    {"q": "Logical–Mathematical\nSolving puzzles and logical problems excites me.", "options": ["A: Always – I love challenges.", "B: Often – I enjoy them.", "C: Sometimes – I try if it’s simple.", "D: Rarely – I avoid puzzles."]},
    {"q": "Spatial–Visual\nI understand ideas better through pictures or diagrams.", "options": ["A: Always – visuals are my best tool.", "B: Often – I prefer diagrams.", "C: Sometimes – I use them if available.", "D: Rarely – I don’t rely on visuals."]},
    {"q": "Interpersonal\nIn group projects, I usually…", "options": ["A: Take the lead and coordinate.", "B: Support actively with others.", "C: Do my part quietly.", "D: Avoid group work."]},
    {"q": "Intrapersonal\nI reflect on my feelings and thoughts.", "options": ["A: Always – I know myself deeply.", "B: Often – I reflect sometimes.", "C: Sometimes – I think a little.", "D: Rarely – I don’t reflect much."]},
    {"q": "Naturalist\nI notice details in nature (plants, animals, weather).", "options": ["A: Always – I’m very observant outdoors.", "B: Often – I notice many things.", "C: Sometimes – only big changes.", "D: Rarely – I don’t pay attention."]}
]



import pandas as pd
from sklearn.ensemble import RandomForestClassifier
import os

# Load and preprocess 10th dataset
csv_path = os.path.join(os.path.dirname(__file__), '10th_prediction_with_skills.csv')
df = pd.read_csv(csv_path, header=0, dtype=str)
df.columns = [col.strip() for col in df.columns]
quiz_cols_10th = [
    'Linguistic',
    'Musical',
    'Bodily',
    'Logical - Mathematical',
    'Spatial-Visualization',
    'Interpersonal',
    'Intrapersonal',
    'Naturalist'
]
career_col_10th = 'Job profession'

def encode_answers_10th(row):
    encoded = []
    for q in quiz_cols_10th:
        val = str(row[q]).strip().upper()
        if val in ['A', 'B', 'C', 'D']:
            encoded.append(ord(val) - ord('A'))
        else:
            encoded.append(0)
    return encoded

X_10th = df.apply(encode_answers_10th, axis=1, result_type='expand')
y_10th = df[career_col_10th].astype(str)

rf_10th = RandomForestClassifier(n_estimators=100, random_state=42)
rf_10th.fit(X_10th, y_10th)

def get_career_recommendations_10th(answers, user_interests=None, user_skills=None):
    encoded = [(ord(a.upper()) - ord('A')) if a else 0 for a in answers[:8]]
    probs = rf_10th.predict_proba([encoded])[0]
    careers = rf_10th.classes_
    match_scores = []
    for idx, career in enumerate(careers):
        quiz_score = probs[idx] * 100
        # Interests match (case-insensitive substring)
        interests_score = 0
        if user_interests:
            career_interests = str(df[df[career_col_10th] == career]['Interests'].iloc[0]).lower()
            if user_interests.lower() in career_interests:
                interests_score = 100
        # Skills match (case-insensitive substring)
        skills_score = 0
        if user_skills:
            career_skills = str(df[df[career_col_10th] == career]['Skills'].iloc[0]).lower()
            if user_skills.lower() in career_skills:
                skills_score = 100
        # Weighted match score
        match_score = 0.65 * quiz_score + 0.25 * interests_score + 0.10 * skills_score
        match_scores.append((career, round(match_score, 2)))
    top_matches = sorted(match_scores, key=lambda x: -x[1])[:3]
    return top_matches
