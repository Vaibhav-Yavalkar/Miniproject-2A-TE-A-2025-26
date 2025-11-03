"""
Enhanced Career Chatbot with Expanded Knowledge Base
Uses pattern matching, keyword extraction, and context awareness
"""

import json
import re
import os
from datetime import datetime
from difflib import get_close_matches

class EnhancedCareerChatbot:
    def __init__(self):
        """Initialize enhanced chatbot with comprehensive knowledge base"""
        
        # Expanded career database
        self.career_knowledge = {
            # Technology Careers
            "data scientist": {
                "description": "Analyzes complex data to help organizations make better decisions using ML and statistics",
                "education": "Bachelor's in Computer Science, Statistics, or Mathematics. Master's preferred",
                "skills": ["Python", "R", "Machine Learning", "Statistics", "SQL", "Data Visualization"],
                "salary": "Rs. 6-25 LPA (fresher to experienced)",
                "growth": "High demand, 30% growth expected",
                "stream": "PCM"
            },
            "software engineer": {
                "description": "Designs, develops, and maintains software applications and systems",
                "education": "B.Tech/BE in Computer Science or related field",
                "skills": ["Programming (Java/Python/C++)", "Data Structures", "Algorithms", "Problem Solving"],
                "salary": "Rs. 4-20 LPA",
                "growth": "Excellent, tech industry booming",
                "stream": "PCM"
            },
            "web developer": {
                "description": "Creates and maintains websites and web applications",
                "education": "B.Tech/BCA or self-taught with portfolio",
                "skills": ["HTML", "CSS", "JavaScript", "React/Angular", "Node.js", "Databases"],
                "salary": "Rs. 3-15 LPA",
                "growth": "Very high demand",
                "stream": "PCM or Commerce"
            },
            
            # Medical Careers
            "doctor": {
                "description": "Diagnoses and treats illnesses, provides medical care to patients",
                "education": "MBBS (5.5 years) + MD/MS specialization (3 years)",
                "skills": ["Medical Knowledge", "Empathy", "Decision Making", "Communication"],
                "salary": "Rs. 6-50 LPA (varies by specialization)",
                "growth": "Always in demand",
                "stream": "PCB"
            },
            "nurse": {
                "description": "Provides patient care, administers medications, assists doctors",
                "education": "B.Sc Nursing (4 years) or GNM (3 years)",
                "skills": ["Patient Care", "Medical Procedures", "Empathy", "Attention to Detail"],
                "salary": "Rs. 2-8 LPA",
                "growth": "High demand, especially post-pandemic",
                "stream": "PCB"
            },
            
            # Business Careers
            "chartered accountant": {
                "description": "Manages financial records, audits, taxation, and financial planning",
                "education": "CA course (3-5 years) after 12th Commerce",
                "skills": ["Accounting", "Taxation", "Auditing", "Financial Analysis"],
                "salary": "Rs. 6-30 LPA",
                "growth": "Excellent, every company needs CAs",
                "stream": "Commerce"
            },
            "business analyst": {
                "description": "Analyzes business processes and recommends improvements",
                "education": "BBA/B.Com + MBA or specialized courses",
                "skills": ["Data Analysis", "Business Strategy", "Communication", "Excel", "SQL"],
                "salary": "Rs. 4-18 LPA",
                "growth": "High demand in corporate sector",
                "stream": "Commerce or PCM"
            },
            
            # Creative Careers
            "graphic designer": {
                "description": "Creates visual content for digital and print media",
                "education": "B.Des/BFA in Graphic Design or self-taught with portfolio",
                "skills": ["Adobe Photoshop", "Illustrator", "Creativity", "Typography", "Color Theory"],
                "salary": "Rs. 2-12 LPA",
                "growth": "Growing with digital marketing boom",
                "stream": "Any stream"
            },
            
            # Law Careers
            "lawyer": {
                "description": "Provides legal advice, represents clients in court",
                "education": "LLB (3 years after graduation) or integrated BA LLB (5 years)",
                "skills": ["Legal Research", "Communication", "Critical Thinking", "Negotiation"],
                "salary": "Rs. 3-25 LPA (varies widely)",
                "growth": "Steady demand",
                "stream": "Arts/Humanities or any stream"
            }
        }
        
        # FAQ Database
        self.faqs = {
            # About PathFinder
            "what is pathfinder": "PathFinder is an AI-powered career guidance platform that helps students discover their ideal career paths through personalized quizzes and ML-based recommendations. We use Random Forest algorithms with 99% accuracy for 12th grade and 85% for 10th grade students.",
            
            "how does pathfinder work": "PathFinder works in 4 steps: 1) You complete your profile with academic details 2) Take our comprehensive quiz (8 questions for 10th, 20 for 12th) 3) Our AI analyzes your responses using weighted scoring (Quiz 40%, Stream 15%, Interests 10%, Skills 10%, etc.) 4) Get top 3 personalized career recommendations with learning resources.",
            
            "is pathfinder free": "Yes! PathFinder is completely free to use. You get unlimited access to quizzes, career recommendations, skills development resources, and our AI chatbot.",
            
            # Quiz Questions
            "how many questions": "For 10th grade: 8 questions covering multiple intelligence types. For 12th grade: 20 comprehensive questions including stream selection, aptitude, personality, and career preferences.",
            
            "how long does quiz take": "10th grade quiz: 5-7 minutes. 12th grade quiz: 10-15 minutes. Take your time to answer honestly for best results!",
            
            "can i retake quiz": "Absolutely! You can retake the quiz anytime. We save your quiz history so you can track how your interests evolve over time.",
            
            # Accuracy & Technology
            "how accurate": "Our 10th grade model has 85% accuracy using Random Forest ML. Our 12th grade weighted system achieves 99.14% accuracy by combining ML predictions (40%) with profile matching (stream, interests, skills, personality, etc.).",
            
            "what technology used": "We use Python Flask backend, Random Forest ML (scikit-learn), TF-IDF for semantic matching, SQLite/MySQL database, and vanilla JavaScript frontend. Our models are trained on 3,599 samples (10th) and 1,160 samples (12th).",
            
            # Career Guidance
            "which stream should i choose": "Stream selection depends on your interests: PCM for Engineering/Tech, PCB for Medical/Biology, Commerce for Business/Finance, Arts for Creative/Humanities. Take our quiz for personalized recommendations!",
            
            "what if low marks": "Don't worry! Many successful people started with average marks. We provide motivational guidance and suggest alternative pathways like diploma courses, ITI, vocational training, and skill-based careers that match your interests.",
            
            "can i change career later": "Yes! Career changes are common. Our platform helps you explore multiple options. Many skills are transferable, and continuous learning opens new opportunities.",
            
            # Specific Streams
            "pcm careers": "PCM stream opens doors to: Engineering (all branches), Data Science, Software Development, Architecture, Pilot, Merchant Navy, Defense Services, Research Scientist, and more!",
            
            "pcb careers": "PCB stream leads to: Medicine (MBBS), Dentistry (BDS), Pharmacy, Nursing, Biotechnology, Microbiology, Forensic Science, Veterinary Science, Physiotherapy, and more!",
            
            "commerce careers": "Commerce stream offers: Chartered Accountancy (CA), Company Secretary (CS), Business Management, Banking, Finance, Economics, Marketing, Entrepreneurship, and more!",
            
            "arts careers": "Arts/Humanities opens: Law, Journalism, Psychology, Social Work, Teaching, Civil Services, Content Writing, Design, Hotel Management, and more!",
            
            # Skills & Education
            "how to improve skills": "1) Identify skills needed for your target career 2) Use our recommended resources (Khan Academy, Coursera, NPTEL for free) 3) Practice regularly 4) Build projects/portfolio 5) Get certifications 6) Network with professionals.",
            
            "free learning resources": "We recommend: Khan Academy, NPTEL, MIT OpenCourseWare, YouTube educational channels, Coursera audit mode, edX, and government skill development programs.",
            
            "paid courses worth it": "Paid courses (Coursera certificates, Udemy, LinkedIn Learning) are worth it if: 1) You need certification for jobs 2) Want structured learning 3) Need mentor support 4) Require hands-on projects. Many free alternatives exist too!",
            
            # Salary & Jobs
            "average salary": "Salaries vary widely by field: Tech (Rs. 4-25 LPA), Medical (Rs. 6-50 LPA), Business (Rs. 3-30 LPA), Creative (Rs. 2-15 LPA). Experience, skills, and location matter more than degree!",
            
            "government vs private": "Government: Job security, pension, work-life balance, slower growth. Private: Higher initial salary, faster growth, performance-based, less security. Choose based on your personality and priorities!",
            
            # Profile & Data
            "what data collected": "We collect: Name, email, academic percentages, stream, interests, skills, and career preferences. We use this ONLY for personalized recommendations. Your data is secure and never shared.",
            
            "how to update profile": "Go to Profile page → Edit your information → Save. You can update anytime. Updated data immediately improves your recommendations!",
        }
        
        # Pattern-based responses
        self.patterns = {
            r"(what|which|tell me).*(career|job|profession).*(after|for).*(10th|tenth)": 
                "After 10th, you can choose: 1) Science (PCM/PCB) for Engineering/Medical 2) Commerce for Business/Finance 3) Arts for Creative/Humanities 4) Vocational courses (ITI, Diploma) for technical skills. Take our 10th quiz for personalized suggestions!",
            
            r"(what|which|tell me).*(career|job|profession).*(after|for).*(12th|twelfth)":
                "After 12th, options depend on your stream. Take our 12th quiz (20 questions) for AI-powered recommendations based on your stream, interests, skills, and personality!",
            
            r"(how|what).*(salary|earn|income|pay)":
                "Salaries vary by field, experience, and location. Entry-level ranges: Tech Rs. 4-8 LPA, Medical Rs. 6-12 LPA, Business Rs. 3-8 LPA. Skills and performance matter more than degree! Which field interests you?",
            
            r"(best|top|highest).*(paying|salary|income)":
                "Highest paying fields in India: 1) Data Science/AI (Rs. 8-25 LPA) 2) Medicine specialists (Rs. 15-50 LPA) 3) Investment Banking (Rs. 10-30 LPA) 4) CA/CS (Rs. 8-30 LPA) 5) Software Engineering (Rs. 6-20 LPA). But choose based on interest, not just money!",
            
            r"(scope|future|demand).*(career|field|job)":
                "High-growth fields: 1) AI/ML/Data Science 2) Cybersecurity 3) Healthcare 4) Renewable Energy 5) Digital Marketing 6) E-commerce 7) Biotechnology. Technology skills are valuable across all fields!",
            
            r"(engineering|btech|be).*(good|worth|should)":
                "Engineering is good if you: 1) Love problem-solving 2) Enjoy math/physics 3) Want technical career 4) Like building things. Not good if: 1) Forced by parents 2) No interest in tech 3) Just for 'safe option'. Take our quiz to see if it matches your profile!",
            
            r"(doctor|mbbs|medical).*(good|worth|should)":
                "Medical career is good if you: 1) Have genuine interest in biology/health 2) Can handle long study hours (5.5 years MBBS + 3 years MD) 3) Have empathy for patients 4) Can handle stress. It's rewarding but demanding. Take our quiz for guidance!",
            
            r"(confused|don't know|not sure).*(career|what to do)":
                "It's completely normal to feel confused! Here's what helps: 1) Take our comprehensive quiz 2) Explore different fields through internships/videos 3) Talk to professionals 4) Consider your interests, not just marks 5) Remember, careers can change! Start with our quiz - it's designed exactly for this!",
            
            r"(parent|family).*(pressure|forcing|want)":
                "Family pressure is common but YOUR career choice matters most. Tips: 1) Have honest conversation with parents 2) Show them data about your preferred field 3) Compromise: try their suggestion for a year 4) Prove yourself through skills/achievements 5) Remember, it's your life! Our quiz can help show objective career matches.",
            
            r"(low|poor|bad).*(marks|percentage|score)":
                "Marks don't define your future! Many successful people had average marks. Options: 1) Skill-based careers (coding, design, content) 2) Vocational training (ITI, Diploma) 3) Entrepreneurship 4) Creative fields 5) Improvement courses. Focus on skills, not just marks. Take our quiz - we consider interests & skills, not just marks!",
        }
        
        # Greeting variations
        self.greetings = {
            "hi", "hello", "hey", "namaste", "good morning", "good afternoon", 
            "good evening", "start", "help", "pathfinder"
        }
        
        # Conversation context
        self.context = {}
    
    def get_response(self, message, user_id=None):
        """
        Get chatbot response for user message
        
        Args:
            message: User's message
            user_id: Optional user ID for context
            
        Returns:
            Response string
        """
        message = message.lower().strip()
        
        # Handle empty message
        if not message:
            return "I didn't catch that. Could you please rephrase your question?"
        
        # Greeting detection
        if any(greeting in message for greeting in self.greetings):
            return self._get_greeting()
        
        # Check FAQ database (exact and fuzzy matching)
        faq_response = self._check_faqs(message)
        if faq_response:
            return faq_response
        
        # Check pattern matching
        pattern_response = self._check_patterns(message)
        if pattern_response:
            return pattern_response
        
        # Check career-specific queries
        career_response = self._check_career_query(message)
        if career_response:
            return career_response
        
        # Check stream-related queries
        stream_response = self._check_stream_query(message)
        if stream_response:
            return stream_response
        
        # Default helpful response
        return self._get_default_response(message)
    
    def _get_greeting(self):
        """Return greeting message"""
        return """Hello! I'm PathFinder's AI Career Assistant!

I can help you with:
[OK] Career recommendations (10th & 12th grade)
[OK] Stream selection guidance (PCM/PCB/Commerce/Arts)
[OK] Salary & job market insights
[OK] Skills development resources
[OK] Educational pathways
[OK] Quiz information

Try asking:
- "What careers after 12th PCM?"
- "How accurate is PathFinder?"
- "What is the salary of a data scientist?"
- "Should I choose engineering?"
- "I'm confused about my career"

What would you like to know?"""
    
    def _check_faqs(self, message):
        """Check if message matches FAQ"""
        # Direct keyword matching
        for question, answer in self.faqs.items():
            if question in message or any(word in message for word in question.split() if len(word) > 3):
                # Check if enough keywords match
                question_words = set(question.split())
                message_words = set(message.split())
                common_words = question_words & message_words
                
                if len(common_words) >= 2 or question in message:
                    return f"[INFO] {answer}"
        
        # Fuzzy matching for close questions
        faq_questions = list(self.faqs.keys())
        matches = get_close_matches(message, faq_questions, n=1, cutoff=0.6)
        if matches:
            return f"[INFO] {self.faqs[matches[0]]}"
        
        return None
    
    def _check_patterns(self, message):
        """Check if message matches any pattern"""
        for pattern, response in self.patterns.items():
            if re.search(pattern, message, re.IGNORECASE):
                return f"[CAREER] {response}"
        return None
    
    def _check_career_query(self, message):
        """Check if asking about specific career"""
        for career, info in self.career_knowledge.items():
            if career in message or any(word in message for word in career.split()):
                return self._format_career_info(career, info)
        return None
    
    def _check_stream_query(self, message):
        """Check stream-related queries"""
        streams = {
            "pcm": "PCM (Physics, Chemistry, Math)",
            "pcb": "PCB (Physics, Chemistry, Biology)",
            "commerce": "Commerce",
            "arts": "Arts/Humanities"
        }
        
        for stream_key, stream_name in streams.items():
            if stream_key in message:
                return self.faqs.get(f"{stream_key} careers", 
                    f"{stream_name} offers diverse career options. Take our quiz for personalized recommendations!")
        return None
    
    def _format_career_info(self, career, info):
        """Format career information"""
        return f"""[CAREER INFO] {career.title()}

{info['description']}

[EDUCATION] {info['education']}

[KEY SKILLS] {', '.join(info['skills'])}

[SALARY RANGE] {info['salary']}

[GROWTH OUTLOOK] {info['growth']}

[RECOMMENDED STREAM] {info['stream']}

Want to know more? Take our quiz for personalized recommendations!"""
    
    def _get_default_response(self, message):
        """Default response when no match found"""
        return """I'm still learning! I can help with:

- Career options after 10th/12th
- Stream selection (PCM/PCB/Commerce/Arts)
- Specific careers (doctor, engineer, CA, etc.)
- Salary information
- Skills development
- Quiz details
- PathFinder features

Try rephrasing your question or ask something specific like:
"What is the salary of a software engineer?"
"Should I choose PCM or PCB?"
"How does PathFinder work?"

You can also take our quiz for personalized career recommendations!"""


# Create global instance
enhanced_chatbot = EnhancedCareerChatbot()


# Test function
if __name__ == '__main__':
    print("=" * 80)
    print("ENHANCED CHATBOT TEST")
    print("=" * 80)
    
    test_questions = [
        "Hello",
        "What is PathFinder?",
        "How accurate is your system?",
        "What careers after 12th PCM?",
        "Tell me about data scientist",
        "I'm confused about my career",
        "What is the salary of a software engineer?",
        "Should I choose engineering?",
        "I have low marks, what should I do?",
        "Government or private job?"
    ]
    
    for question in test_questions:
        print(f"\n{'='*80}")
        print(f"Q: {question}")
        print(f"{'='*80}")
        response = enhanced_chatbot.get_response(question)
        print(response)
    
    print("\n" + "=" * 80)
    print("TEST COMPLETE")
    print("=" * 80)
