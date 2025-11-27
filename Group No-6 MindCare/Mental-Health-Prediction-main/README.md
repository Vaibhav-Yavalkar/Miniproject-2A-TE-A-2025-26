# 🧠 Mental Health Prediction System

A comprehensive web application that uses machine learning to predict mental health treatment needs and provides extensive support features for users' mental health journey.

## 🌟 Features

### 🔍 **Enhanced Assessment & Prediction**
- **Comprehensive Mental Health Assessment**: 21-question survey covering demographics, work environment, family history, and mental health symptoms
- **Machine Learning Prediction**: Advanced ML model predicts whether an individual requires mental health treatment
- **Risk Level Assessment**: Provides Low/Medium/High risk categorization
- **Personalized Recommendations**: Tailored advice based on assessment results

### 📊 **Progress Tracking Dashboard**
- **Mood Tracking**: Daily mood check-ins with emoji-based interface
- **Stress Level Monitoring**: 1-5 scale stress tracking over time
- **Interactive Charts**: Visual representation of mood and stress trends using Chart.js
- **Assessment History**: Complete record of all assessments taken
- **Data Export**: CSV export functionality for personal records
- **Statistics Overview**: Key metrics including total check-ins, average stress, and excellent days

### 📚 **Resource Library & Support**
- **Professional Help Directory**: Links to therapists, psychiatrists, and mental health professionals
- **Crisis Support**: 24/7 crisis hotlines and emergency resources
- **Educational Content**: Mental health information and educational resources
- **Self-Help Tools**: Meditation apps, relaxation tools, and AI therapy resources
- **Support Groups**: Local and online support group directories
- **Workplace Mental Health**: Resources specifically for workplace wellness

### 👥 **Community Features**
- **Support Groups**: Virtual support groups for different mental health challenges
- **Success Stories**: Inspirational recovery stories from community members
- **Peer Support Chat**: Real-time community chat for immediate support
- **Expert Q&A Sessions**: Live sessions with mental health professionals
- **Anonymous Support**: Safe, anonymous environment for sharing experiences

## 🗂️ Dataset Information

### **Dataset Source**
The system uses the **Mental Health in Tech Survey** dataset, which contains responses from individuals working in the technology industry regarding their mental health experiences.

### **Dataset Features**
The dataset includes 1,261 responses with the following key features:

#### **Demographic Information**
- `Age`: Respondent's age
- `Gender`: Gender identity
- `Country`: Country of residence
- `State`: State/province (US/Canada)

#### **Work Environment**
- `self_employed`: Whether the person is self-employed
- `no_employees`: Number of employees at the company
- `remote_work`: Whether the person works remotely
- `tech_company`: Whether the company is a technology company

#### **Mental Health Factors**
- `family_history`: Family history of mental illness
- `treatment`: Whether the person has sought treatment for mental health
- `work_interfere`: How much mental health interferes with work
- `benefits`: Whether the company provides mental health benefits
- `care_options`: Available care options
- `wellness_program`: Whether the company has a wellness program
- `seek_help`: Whether the person would seek help for mental health
- `anonymity`: Whether anonymity is protected when seeking help

#### **Workplace Support**
- `leave`: How easy it is to take medical leave
- `mental_health_consequence`: Consequences of discussing mental health
- `phys_health_consequence`: Consequences of discussing physical health
- `coworkers`: Coworker support for mental health
- `supervisor`: Supervisor support for mental health
- `mental_health_interview`: Mental health discussion in interviews
- `phys_health_interview`: Physical health discussion in interviews
- `mental_vs_physical`: Whether mental health is treated equally to physical health
- `obs_consequence`: Observed negative consequences for mental health

### **Target Variable**
- `treatment`: Binary classification (Yes/No) indicating whether the person requires mental health treatment

## 🛠️ Technical Implementation

### **Backend Technology**
- **Flask**: Python web framework for the application
- **MySQL**: Database for user management and data storage
- **Scikit-learn**: Machine learning library for the prediction model
- **Pandas**: Data manipulation and analysis
- **Joblib**: Model serialization and loading

### **Frontend Technology**
- **HTML5/CSS3**: Modern, responsive web design
- **JavaScript**: Interactive features and chart visualization
- **Chart.js**: Data visualization for progress tracking
- **CSS Grid/Flexbox**: Responsive layout design

### **Machine Learning Model**
- **Algorithm**: Random Forest Classifier
- **Features**: 21 categorical and numerical features
- **Preprocessing**: Label encoding for categorical variables
- **Model Performance**: Optimized for accuracy and interpretability

### **Database Schema**
```sql
-- Users table
CREATE TABLE users (
    id INT AUTO_INCREMENT PRIMARY KEY,
    username VARCHAR(50) UNIQUE NOT NULL,
    password VARCHAR(255) NOT NULL,
    email VARCHAR(100) UNIQUE NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    is_active BOOLEAN DEFAULT TRUE
);

-- Progress tracking
CREATE TABLE user_progress (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT,
    mood VARCHAR(50) NOT NULL,
    stress_level INT NOT NULL,
    notes TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id)
);

-- Assessment history
CREATE TABLE assessment_history (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT,
    prediction_result VARCHAR(100) NOT NULL,
    assessment_data JSON,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id)
);
```

## 🚀 Installation & Setup

### **Prerequisites**
- Python 3.7+
- MySQL Server
- pip (Python package manager)

### **Installation Steps**

1. **Clone the repository**
   ```bash
   git clone https://github.com/yourusername/mental-health-prediction.git
   cd mental-health-prediction/ML_Project/data/Flask
   ```

2. **Install Python dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Set up MySQL database**
   ```sql
   CREATE DATABASE mental_health_db;
   CREATE USER 'mental_health_user'@'localhost' IDENTIFIED BY 'your_password';
   GRANT ALL PRIVILEGES ON mental_health_db.* TO 'mental_health_user'@'localhost';
   FLUSH PRIVILEGES;
   ```

4. **Configure database connection**
   Edit `config.py` with your MySQL credentials:
   ```python
   class Config:
       SECRET_KEY = 'your-secret-key'
       MYSQL_HOST = 'localhost'
       MYSQL_USER = 'mental_health_user'
       MYSQL_PASSWORD = 'your_password'
       MYSQL_DB = 'mental_health_db'
   ```

5. **Run the application**
   ```bash
   python app.py
   ```

6. **Access the application**
   Open your browser and go to `http://localhost:5000`

## 📊 How It Works

### **1. User Registration & Authentication**
- Users create accounts with username, email, and password
- Secure password hashing using SHA-256
- Session management for authenticated users

### **2. Mental Health Assessment**
- Users complete a 21-question survey
- Questions cover demographics, work environment, and mental health factors
- Data is preprocessed and fed into the ML model

### **3. Machine Learning Prediction**
- The trained Random Forest model analyzes the input data
- Model predicts whether treatment is required (Yes/No)
- Results are categorized into risk levels (Low/Medium/High)

### **4. Enhanced Results Display**
- **Risk Assessment**: Visual indicators for risk level
- **Personalized Recommendations**: Specific advice based on results
- **Crisis Support**: Emergency resources for high-risk cases
- **Resource Links**: Relevant mental health resources

### **5. Progress Tracking**
- Users can log daily mood and stress levels
- Interactive charts show trends over time
- Assessment history is maintained
- Data can be exported for personal records

### **6. Community Support**
- Virtual support groups for different needs
- Success stories for inspiration
- Real-time chat for peer support
- Expert Q&A sessions

## 🔒 Security Features

- **Password Hashing**: Secure SHA-256 password encryption
- **Session Management**: Secure user sessions with expiration
- **SQL Injection Prevention**: Parameterized queries
- **Input Validation**: Form data validation and sanitization
- **CSRF Protection**: Cross-site request forgery protection

## 📈 Model Performance

The machine learning model has been trained and optimized for:
- **Accuracy**: High prediction accuracy on mental health treatment needs
- **Interpretability**: Clear feature importance for understanding predictions
- **Generalization**: Good performance on unseen data
- **Bias Mitigation**: Efforts to reduce demographic bias in predictions

## 🤝 Contributing

We welcome contributions to improve the mental health prediction system:

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit your changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to the branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

## 📝 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🆘 Crisis Support

If you or someone you know is in crisis:

- **National Suicide Prevention Lifeline**: 988
- **Crisis Text Line**: Text HOME to 741741
- **Emergency Services**: 911 (US) or your local emergency number

## 📞 Support

For technical support or questions about the application:
- Create an issue in the GitHub repository
- Contact the development team
- Check the documentation in the `/documantation` folder

---

**Disclaimer**: This application is for educational and supportive purposes only. It is not a substitute for professional medical advice, diagnosis, or treatment. Always seek the advice of qualified mental health professionals for any mental health concerns.

