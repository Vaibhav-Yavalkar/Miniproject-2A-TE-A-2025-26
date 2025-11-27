# Model Analysis for Mental Health Prediction

This comprehensive analysis script evaluates and compares multiple machine learning models for mental health prediction, including SVM models that were missing from the original notebook.

## 📊 What This Analysis Provides

### Models Tested:
1. **Logistic Regression**
2. **K-Nearest Neighbors (KNN)**
3. **Decision Tree**
4. **Random Forest**
5. **AdaBoost** (Original best model)
6. **Gradient Boosting**
7. **SVM (Linear Kernel)** ⭐ *Newly added*
8. **SVM (RBF Kernel)** ⭐ *Newly added*

### Metrics Calculated:
- **Accuracy Score**
- **Precision**
- **Recall**
- **F1-Score**
- **ROC-AUC Score**

### Visualizations Generated:
1. **Accuracy Comparison Bar Chart** - Shows accuracy of all models
2. **Metrics Heatmap** - Color-coded comparison of all metrics
3. **Cross-Validation Comparison** - 5-fold CV results with error bars
4. **Confusion Matrices** - For all models side by side
5. **ROC Curves** - For models supporting probability prediction

## 🚀 How to Run

### Prerequisites:
```bash
pip install -r analysis_requirements.txt
```

### Run the Analysis:
```bash
python model_analysis.py
```

## 📈 Output Files Generated:

1. **`model_accuracy_comparison.png`** - Bar chart comparing model accuracies
2. **`model_metrics_heatmap.png`** - Heatmap of all performance metrics
3. **`cv_accuracy_comparison.png`** - Cross-validation results with error bars
4. **`confusion_matrices.png`** - Confusion matrices for all models
5. **`roc_curves.png`** - ROC curves comparison
6. **`model_performance_summary.csv`** - Detailed results in CSV format

## 📋 Console Output:

The script will print:
- Dataset information (shape, train/test split)
- Detailed performance table for all models
- Cross-validation results (5-fold)
- Best model identification

## 🔍 Key Features:

### SVM Models Added:
- **SVM (Linear)**: Good for linearly separable data
- **SVM (RBF)**: Good for non-linear patterns

### Comprehensive Evaluation:
- **Hold-out validation** on test set
- **5-fold cross-validation** for robust results
- **Multiple metrics** beyond just accuracy
- **Statistical significance** with standard deviations

### Professional Visualizations:
- High-resolution plots (300 DPI)
- Consistent color schemes
- Clear labels and legends
- Publication-ready figures

## 📊 Expected Results:

Based on typical mental health datasets, you can expect:
- **AdaBoost**: Usually performs well (original best model)
- **Random Forest**: Good performance with feature importance
- **SVM**: May perform well depending on data characteristics
- **Logistic Regression**: Good baseline performance

## 🎯 Use Cases:

1. **Academic Reports**: Use generated plots in presentations/papers
2. **Model Selection**: Compare models before deployment
3. **Performance Documentation**: Keep records of model performance
4. **Research**: Analyze which algorithms work best for mental health data

## ⚠️ Notes:

- The script uses the same preprocessing as the original notebook
- All models use the same train/test split for fair comparison
- SVM models may take longer to train on large datasets
- Results may vary slightly due to random seeds

## 🔧 Customization:

You can modify the script to:
- Add more models (XGBoost, Neural Networks, etc.)
- Change evaluation metrics
- Adjust visualization styles
- Modify cross-validation parameters

---

**Run this analysis to get comprehensive insights into your mental health prediction models!** 🧠📊
