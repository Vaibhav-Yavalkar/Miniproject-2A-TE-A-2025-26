"""
Mental Health Prediction Model Analysis
=====================================
This script analyzes and visualizes the performance of different ML models
used in the Mental Health Prediction project.
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from sklearn.model_selection import train_test_split, cross_val_score, StratifiedKFold
from sklearn.preprocessing import StandardScaler, OrdinalEncoder, LabelEncoder
from sklearn.compose import ColumnTransformer
#from sklearn.linear_model import LogisticRegression
#from sklearn.tree import DecisionTreeClassifier
#from sklearn.neighbors import KNeighborsClassifier
from sklearn.ensemble import RandomForestClassifier, AdaBoostClassifier, GradientBoostingClassifier
from sklearn.svm import SVC
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score, roc_auc_score, confusion_matrix, classification_report, roc_curve
import warnings
warnings.filterwarnings('ignore')

# Set style for better plots
plt.style.use('seaborn-v0_8')
sns.set_palette("husl")

def load_and_preprocess_data():
    """Load and preprocess the mental health dataset"""
    print("Loading and preprocessing data...")
    
    # Load data
    data = pd.read_csv('Mental-Health-Prediction-main\ML_Project\data\survey.csv')
    
    # Data preprocessing (same as in notebook)
    data['self_employed'] = data['self_employed'].fillna('No')
    data['work_interfere'] = data['work_interfere'].fillna('Sometimes')
    
    # Drop unwanted columns
    columns_to_drop = ['Country', 'Timestamp', 'state', 'comments', 'leave']
    data.drop(columns=[col for col in columns_to_drop if col in data.columns], inplace=True)
    
    # Clean age data
    data['Age'] = pd.to_numeric(data['Age'], errors='coerce')
    data = data.loc[(data['Age'] > 0) & (data['Age'] < 100)].copy()
    data.dropna(subset=['Age'], inplace=True)
    
    # Standardize text data
    cat_cols = data.select_dtypes(include='object').columns
    for col in cat_cols:
        data[col] = data[col].astype(str).str.strip().str.title()
    
    # Prepare features and target
    X = data.drop('treatment', axis=1)
    y = data['treatment']
    
    # Encode target
    le = LabelEncoder()
    y = le.fit_transform(y)
    
    # Prepare features
    num_cols = ['Age']
    cat_cols = [col for col in X.columns if col not in num_cols]
    
    # Column transformer
    ct = ColumnTransformer(
        transformers=[
            ('num', StandardScaler(), num_cols),
            ('cat', OrdinalEncoder(handle_unknown='use_encoded_value', unknown_value=-1), cat_cols)
        ]
    )
    
    X_transformed = ct.fit_transform(X)
    
    return X_transformed, y, data

def train_models(X_train, X_test, y_train, y_test):
    """Train multiple models and return results"""
    print("Training models...")
    
    # Define models - Only SVM and Random Forest
    models = {
        'Random Forest': RandomForestClassifier(random_state=49),
        'SVM (Linear)': SVC(kernel='linear', random_state=49, probability=True),
        'SVM (RBF)': SVC(kernel='rbf', random_state=49, probability=True)
    }
    
    results = {}
    
    for name, model in models.items():
        print(f"Training {name}...")
        model.fit(X_train, y_train)
        y_pred = model.predict(X_test)
        
        # Calculate metrics
        accuracy = accuracy_score(y_test, y_pred)
        precision = precision_score(y_test, y_pred, average='weighted')
        recall = recall_score(y_test, y_pred, average='weighted')
        f1 = f1_score(y_test, y_pred, average='weighted')
        
        # ROC AUC (for binary classification)
        if hasattr(model, 'predict_proba'):
            y_proba = model.predict_proba(X_test)[:, 1]
            roc_auc = roc_auc_score(y_test, y_proba)
        else:
            roc_auc = 0.0
        
        results[name] = {
            'model': model,
            'accuracy': accuracy,
            'precision': precision,
            'recall': recall,
            'f1_score': f1,
            'roc_auc': roc_auc,
            'predictions': y_pred
        }
    
    return results

def cross_validation_analysis(X, y, models):
    """Perform cross-validation analysis"""
    print("Performing cross-validation analysis...")
    
    skf = StratifiedKFold(n_splits=5, shuffle=True, random_state=49)
    cv_results = {}
    
    for name, model in models.items():
        scores = cross_val_score(model, X, y, cv=skf, scoring='accuracy')
        cv_results[name] = {
            'scores': scores,
            'mean': np.mean(scores),
            'std': np.std(scores)
        }
    
    return cv_results

def create_accuracy_comparison_plot(results):
    """Create accuracy comparison bar plot"""
    plt.figure(figsize=(12, 8))
    
    models = list(results.keys())
    accuracies = [results[model]['accuracy'] for model in models]
    
    bars = plt.bar(models, accuracies, color=plt.cm.viridis(np.linspace(0, 1, len(models))))
    
    # Add value labels on bars
    for bar, acc in zip(bars, accuracies):
        plt.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.01, 
                f'{acc:.3f}', ha='center', va='bottom', fontweight='bold')
    
    plt.title('Model Accuracy Comparison', fontsize=16, fontweight='bold')
    plt.xlabel('Models', fontsize=12)
    plt.ylabel('Accuracy Score', fontsize=12)
    plt.xticks(rotation=45, ha='right')
    plt.ylim(0, 1.1)
    plt.grid(axis='y', alpha=0.3)
    plt.tight_layout()
    plt.savefig('model_accuracy_comparison.png', dpi=300, bbox_inches='tight')
    plt.show()

def create_metrics_heatmap(results):
    """Create metrics comparison heatmap"""
    plt.figure(figsize=(10, 8))
    
    metrics_data = []
    for model_name, result in results.items():
        metrics_data.append([
            result['accuracy'],
            result['precision'],
            result['recall'],
            result['f1_score'],
            result['roc_auc']
        ])
    
    metrics_df = pd.DataFrame(metrics_data, 
                             index=list(results.keys()),
                             columns=['Accuracy', 'Precision', 'Recall', 'F1-Score', 'ROC-AUC'])
    
    sns.heatmap(metrics_df, annot=True, cmap='YlOrRd', fmt='.3f', 
                cbar_kws={'label': 'Score'})
    plt.title('Model Performance Metrics Heatmap', fontsize=16, fontweight='bold')
    plt.xlabel('Metrics', fontsize=12)
    plt.ylabel('Models', fontsize=12)
    plt.xticks(rotation=0)
    plt.yticks(rotation=0)
    plt.tight_layout()
    plt.savefig('model_metrics_heatmap.png', dpi=300, bbox_inches='tight')
    plt.show()

def create_cv_comparison_plot(cv_results):
    """Create cross-validation comparison plot"""
    plt.figure(figsize=(12, 8))
    
    models = list(cv_results.keys())
    means = [cv_results[model]['mean'] for model in models]
    stds = [cv_results[model]['std'] for model in models]
    
    bars = plt.bar(models, means, yerr=stds, capsize=5, 
                   color=plt.cm.plasma(np.linspace(0, 1, len(models))))
    
    # Add value labels
    for bar, mean, std in zip(bars, means, stds):
        plt.text(bar.get_x() + bar.get_width()/2, bar.get_height() + std + 0.01, 
                f'{mean:.3f}±{std:.3f}', ha='center', va='bottom', fontweight='bold')
    
    plt.title('Cross-Validation Accuracy Comparison (5-Fold)', fontsize=16, fontweight='bold')
    plt.xlabel('Models', fontsize=12)
    plt.ylabel('Accuracy Score', fontsize=12)
    plt.xticks(rotation=45, ha='right')
    plt.ylim(0, 1.1)
    plt.grid(axis='y', alpha=0.3)
    plt.tight_layout()
    plt.savefig('cv_accuracy_comparison.png', dpi=300, bbox_inches='tight')
    plt.show()

def create_confusion_matrices(results, y_test):
    """Create confusion matrices for all models"""
    n_models = len(results)
    n_cols = 4
    n_rows = (n_models + n_cols - 1) // n_cols
    
    plt.figure(figsize=(16, 4 * n_rows))
    
    for i, (model_name, result) in enumerate(results.items()):
        plt.subplot(n_rows, n_cols, i + 1)
        
        cm = confusion_matrix(y_test, result['predictions'])
        sns.heatmap(cm, annot=True, fmt='d', cmap='Blues', 
                   xticklabels=['No Treatment', 'Treatment'],
                   yticklabels=['No Treatment', 'Treatment'])
        
        plt.title(f'{model_name}\nAccuracy: {result["accuracy"]:.3f}', 
                 fontweight='bold')
        plt.xlabel('Predicted')
        plt.ylabel('Actual')
    
    plt.tight_layout()
    plt.savefig('confusion_matrices.png', dpi=300, bbox_inches='tight')
    plt.show()

def create_roc_curves(results, y_test, X_test):
    """Create ROC curves for models that support predict_proba"""
    plt.figure(figsize=(10, 8))
    
    for model_name, result in results.items():
        if hasattr(result['model'], 'predict_proba'):
            y_proba = result['model'].predict_proba(X_test)[:, 1]
            fpr, tpr, _ = roc_curve(y_test, y_proba)
            roc_auc = roc_auc_score(y_test, y_proba)
            
            plt.plot(fpr, tpr, label=f'{model_name} (AUC = {roc_auc:.3f})', linewidth=2)
    
    plt.plot([0, 1], [0, 1], 'k--', label='Random Classifier')
    plt.xlim([0.0, 1.0])
    plt.ylim([0.0, 1.05])
    plt.xlabel('False Positive Rate')
    plt.ylabel('True Positive Rate')
    plt.title('ROC Curves Comparison', fontsize=16, fontweight='bold')
    plt.legend(loc="lower right")
    plt.grid(alpha=0.3)
    plt.tight_layout()
    plt.savefig('roc_curves.png', dpi=300, bbox_inches='tight')
    plt.show()

def print_detailed_results(results):
    """Print detailed results table"""
    print("\n" + "="*80)
    print("DETAILED MODEL PERFORMANCE RESULTS")
    print("="*80)
    
    # Create results DataFrame
    results_data = []
    for model_name, result in results.items():
        results_data.append({
            'Model': model_name,
            'Accuracy': f"{result['accuracy']:.4f}",
            'Precision': f"{result['precision']:.4f}",
            'Recall': f"{result['recall']:.4f}",
            'F1-Score': f"{result['f1_score']:.4f}",
            'ROC-AUC': f"{result['roc_auc']:.4f}"
        })
    
    results_df = pd.DataFrame(results_data)
    print(results_df.to_string(index=False))
    
    # Find best model
    best_model = max(results.items(), key=lambda x: x[1]['accuracy'])
    print(f"\n🏆 BEST MODEL: {best_model[0]}")
    print(f"   Accuracy: {best_model[1]['accuracy']:.4f}")
    print(f"   F1-Score: {best_model[1]['f1_score']:.4f}")

def print_cv_results(cv_results):
    """Print cross-validation results"""
    print("\n" + "="*60)
    print("CROSS-VALIDATION RESULTS (5-Fold)")
    print("="*60)
    
    for model_name, result in cv_results.items():
        print(f"{model_name}:")
        print(f"  Mean Accuracy: {result['mean']:.4f} ± {result['std']:.4f}")
        print(f"  Individual Scores: {[f'{score:.3f}' for score in result['scores']]}")
        print("-" * 40)

def main():
    """Main function to run the complete analysis"""
    print("🧠 Mental Health Prediction Model Analysis")
    print("="*50)
    
    # Load and preprocess data
    X, y, data = load_and_preprocess_data()
    
    # Split data
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.3, random_state=49, stratify=y
    )
    
    print(f"Dataset shape: {data.shape}")
    print(f"Training set: {X_train.shape[0]} samples")
    print(f"Test set: {X_test.shape[0]} samples")
    print(f"Features: {X_train.shape[1]}")
    
    # Train models
    results = train_models(X_train, X_test, y_train, y_test)
    
    # Cross-validation analysis
    models_for_cv = {name: result['model'] for name, result in results.items()}
    cv_results = cross_validation_analysis(X, y, models_for_cv)
    
    # Print results
    print_detailed_results(results)
    print_cv_results(cv_results)
    
    # Create visualizations
    print("\n📊 Creating visualizations...")
    create_accuracy_comparison_plot(results)
    create_metrics_heatmap(results)
    create_cv_comparison_plot(cv_results)
    create_confusion_matrices(results, y_test)
    create_roc_curves(results, y_test, X_test)
    
    print("\n✅ Analysis complete! Check the generated PNG files for visualizations.")
    
    # Save results to CSV
    results_summary = []
    for model_name, result in results.items():
        results_summary.append({
            'Model': model_name,
            'Accuracy': result['accuracy'],
            'Precision': result['precision'],
            'Recall': result['recall'],
            'F1_Score': result['f1_score'],
            'ROC_AUC': result['roc_auc']
        })
    
    results_df = pd.DataFrame(results_summary)
    results_df.to_csv('model_performance_summary.csv', index=False)
    print("📄 Results saved to 'model_performance_summary.csv'")

if __name__ == "__main__":
    main()
