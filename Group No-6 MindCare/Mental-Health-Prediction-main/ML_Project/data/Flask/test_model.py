#!/usr/bin/env python3
"""
Test script to verify ML model loading and prediction functionality
"""

import pickle
import joblib
import pandas as pd
import os

def test_model_loading():
    """Test if the ML model loads successfully"""
    print("Testing ML model loading...")
    
    # Get current directory
    current_dir = os.path.dirname(os.path.abspath(__file__))
    model_path = os.path.join(current_dir, "model.pkl")
    feature_values_path = os.path.join(current_dir, "feature_values.pkl")
    
    print(f"Model path: {model_path}")
    print(f"Feature values path: {feature_values_path}")
    print(f"Model file exists: {os.path.exists(model_path)}")
    print(f"Feature values file exists: {os.path.exists(feature_values_path)}")
    
    try:
        # Load the model
        model = pickle.load(open(model_path, "rb"))
        ct = joblib.load(feature_values_path)
        print("✅ ML model loaded successfully!")
        
        # Test prediction
        test_data = [[
            25,  # Age
            "Male",  # Gender
            "No",  # self_employed
            "No",  # family_history
            "Never",  # work_interfere
            "1-5",  # no_employees
            "No",  # remote_work
            "Yes",  # tech_company
            "Yes",  # benefits
            "Yes",  # care_options
            "No",  # wellness_program
            "Yes",  # seek_help
            "Yes",  # anonymity
            "No",  # mental_health_consequence
            "No",  # phys_health_consequence
            "Some of them",  # coworkers
            "Yes",  # supervisor
            "No",  # mental_health_interview
            "No",  # phys_health_interview
            "Yes",  # mental_vs_physical
            "No"  # obs_consequence
        ]]
        
        # Column names
        feature_cols = [
            'Age', 'Gender', 'self_employed', 'family_history', 'work_interfere',
            'no_employees', 'remote_work', 'tech_company', 'benefits', 'care_options',
            'wellness_program', 'seek_help', 'anonymity',
            'mental_health_consequence', 'phys_health_consequence', 'coworkers',
            'supervisor', 'mental_health_interview', 'phys_health_interview',
            'mental_vs_physical', 'obs_consequence'
        ]
        
        # Convert to DataFrame
        df = pd.DataFrame(test_data, columns=feature_cols)
        
        # Transform and predict
        transformed = ct.transform(df)
        prediction = model.predict(transformed)[0]
        
        result = "requires" if prediction == 1 else "doesn't require"
        print(f"✅ Test prediction successful: This person {result} mental health treatment.")
        print(f"Prediction value: {prediction}")
        
        return True
        
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    success = test_model_loading()
    if success:
        print("\n🎉 All tests passed! The ML model is working correctly.")
    else:
        print("\n💥 Tests failed! There are issues with the ML model.")
