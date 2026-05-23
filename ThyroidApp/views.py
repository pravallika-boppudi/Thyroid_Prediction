from django.shortcuts import render
import os
import pandas as pd
from sklearn.preprocessing import LabelEncoder
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from django.conf import settings

# ====== PATH CONFIGURATION ======
BASE_DIR = os.path.dirname(__file__)
DATASET_PATH = os.path.join(BASE_DIR, r'C:\Users\prava\OneDrive\Desktop\Thyroid Prediction\code\ThyroidPro\media\Thyroid_disease_balanced_dataset.csv')

# ====== GLOBAL MODEL VARIABLES ======
MODEL = None
FEATURES = None


# ====== MACHINE LEARNING FUNCTIONS ======

def train_model():
    """Train the Random Forest model on the Thyroid dataset (kept in memory)."""
    global MODEL, FEATURES

    if not os.path.exists(DATASET_PATH):
        raise FileNotFoundError(f"Dataset not found at: {DATASET_PATH}")

    # Load dataset
    df = pd.read_csv(DATASET_PATH)

    # Standardize column names
    df.columns = df.columns.str.lower()

    # Handle missing or invalid values
    df.replace('?', pd.NA, inplace=True)
    df.fillna(0, inplace=True)

    # Encode categorical columns if needed
    for col in df.select_dtypes(include=['object']).columns:
        le = LabelEncoder()
        df[col] = le.fit_transform(df[col])

    # Split features and target
    X = df.drop('thyroid', axis=1)
    y = df['thyroid']

    # Split into train/test
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=y
    )

    # Train Random Forest model
    model = RandomForestClassifier(n_estimators=200, random_state=42)
    model.fit(X_train, y_train)

    MODEL = model
    FEATURES = list(X.columns)
    print("✅ Model trained successfully (in memory).")


def predict_thyroid(input_data):
    """Predict thyroid condition from input data."""
    global MODEL, FEATURES

    if MODEL is None or FEATURES is None:
        train_model()

    # Convert keys to lowercase to match training features
    input_data = {k.lower(): v for k, v in input_data.items()}

    # Keep only required features
    formatted_data = {f: input_data.get(f, 0) for f in FEATURES}

    # Create DataFrame for prediction
    df = pd.DataFrame([formatted_data])

    # Predict
    prediction = MODEL.predict(df)[0]

    return "✅ Thyroid Detected" if prediction == 1 else "❌ No Thyroid Detected"


# ====== DJANGO VIEW ======

def home(request):
    """Render input form and handle prediction."""
    if request.method == 'POST':
        try:
            # Get user input from form
            input_data = {
                'age': float(request.POST.get('age', 0)),
                'sex': int(request.POST.get('sex', 0)),
                'tsh': float(request.POST.get('tsh', 0)),
                't3': float(request.POST.get('t3', 0)),
                't4u': float(request.POST.get('t4u', 0)),
                'fti': float(request.POST.get('fti', 0)),
                'on_thyroxine': int(request.POST.get('on_thyroxine', 0)),
                'query_hypothyroid': int(request.POST.get('query_hypothyroid', 0)),
                'pregnant': int(request.POST.get('pregnant', 0)),
            }

            # Predict result
            result = predict_thyroid(input_data)

            return render(request, 'ThyroidApp/result.html', {'result': result})

        except Exception as e:
            return render(request, 'ThyroidApp/result.html', {'result': f"⚠️ Error: {str(e)}"})

    return render(request, 'ThyroidApp/home.html')


import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, confusion_matrix
import io, base64
from django.shortcuts import render

def training_part(request):
    # Load dataset
    data = pd.read_csv(r"C:\Users\prava\OneDrive\Desktop\Thyroid Prediction\code\ThyroidPro\media\Thyroid_disease_balanced_dataset.csv")

    # Handle categorical features (convert non-numeric to numeric)
    for col in data.columns:
        if data[col].dtype == 'object':
            data[col] = data[col].astype('category').cat.codes

    # Check if target column is named correctly
    if 'thyroid' not in data.columns:
        # Try to detect target automatically (last column fallback)
        target_col = data.columns[-1]
    else:
        target_col = 'thyroid'

    # Split features and target
    X = data.drop(target_col, axis=1)
    y = data[target_col]

    # Train-test split
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

    # Train model
    model = RandomForestClassifier(random_state=42)
    model.fit(X_train, y_train)

    # Predictions
    y_pred = model.predict(X_test)

    # Accuracy
    train_acc = accuracy_score(y_train, model.predict(X_train))
    test_acc = accuracy_score(y_test, y_pred)

    # Confusion Matrix plot
    cm = confusion_matrix(y_test, y_pred)
    plt.figure(figsize=(6,5))
    sns.heatmap(cm, annot=True, fmt='d', cmap='Blues')
    plt.title("Confusion Matrix")
    plt.xlabel("Predicted")
    plt.ylabel("Actual")
    buf = io.BytesIO()
    plt.savefig(buf, format='png')
    buf.seek(0)
    confusion_plot = base64.b64encode(buf.getvalue()).decode('utf-8')
    buf.close()
    plt.close()

    # Feature Importance plot
    importances = pd.Series(model.feature_importances_, index=X.columns)
    top_features = importances.sort_values(ascending=False).head(10)
    plt.figure(figsize=(8,6))
    sns.barplot(x=top_features, y=top_features.index, palette='viridis')
    plt.title("Top 10 Feature Importances")
    plt.xlabel("Importance")
    plt.ylabel("Feature")
    buf2 = io.BytesIO()
    plt.savefig(buf2, format='png')
    buf2.seek(0)
    importance_plot = base64.b64encode(buf2.getvalue()).decode('utf-8')
    buf2.close()
    plt.close()

    context = {
        'train_acc': round(train_acc * 100, 2),
        'test_acc': round(test_acc * 100, 2),
        'confusion_plot': confusion_plot,
        'importance_plot': importance_plot,
    }

    return render(request, 'ThyroidApp/training.html', context)

def DatasetView(request):
    path = settings.MEDIA_ROOT + "//" + 'Thyroid_disease_balanced_dataset.csv'
    df = pd.read_csv(path, nrows=100)
    df = df.to_html
    return render(request, 'ThyroidApp/viewdataset.html', {'data': df})

