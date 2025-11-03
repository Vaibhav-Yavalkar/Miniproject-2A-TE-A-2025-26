# Quiz questions for After 12th (20 questions across 5 sections)
# Complete quiz system with Random Forest ML algorithm integration

# Import the complete quiz questions and recommendation system
from career_recommendation_12th import QUIZ_QUESTIONS_12TH, CareerRecommendation12th

# Complete 20-question quiz for 12th grade students
quiz_questions_12th = [
    # Q1: STREAM SELECTION - MOST IMPORTANT (15% weight)
    {"q": "What is your stream in 12th grade?", 
     "options": ["A) PCM (Physics, Chemistry, Math)", "B) PCB (Physics, Chemistry, Biology)", "C) Commerce (with or without Math)", "D) Arts/Humanities"], 
     "section": "stream"},
    
    # Phase 1: Core Stream Selection (Q2-Q4)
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
    
    # Phase 4: Domain Specialization (Q14-Q20)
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
     "section": "specialization"},
    
    # Q20: Final Career Direction Question
    {"q": "Long-term Vision: In 10 years, you see yourself:", 
     "options": ["A) Leading a tech startup or being a senior software architect.", "B) Conducting groundbreaking research or practicing as a healthcare professional.", "C) Managing a large business division or running your own company.", "D) Being recognized as a creative expert in your artistic field."], 
     "section": "career_vision"}
]

# Random Forest ML Algorithm Integration
# The CareerRecommendation12th class provides the complete ML implementation
# with Random Forest algorithm trained on 12th_data.csv dataset

def get_career_recommendations_12th(answers, user_profile=None):
    """
    Get AI-powered career recommendations using Random Forest algorithm
    
    Args:
        answers: List of quiz answers (A, B, C, D)
        user_profile: User profile data for enhanced recommendations
    
    Returns:
        List of career recommendations with match scores
    """
    # Initialize the ML recommendation system
    career_system = CareerRecommendation12th()
    
    # Train the Random Forest model if not already trained
    if not career_system.is_trained:
        career_system.train_model()
    
    # Get AI-powered recommendations
    recommendations = career_system.get_recommendations(answers, user_profile)
    
    return recommendations

# Export the quiz questions for use in the main application
__all__ = ['quiz_questions_12th', 'get_career_recommendations_12th']
