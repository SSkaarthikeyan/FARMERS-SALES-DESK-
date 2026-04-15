import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import accuracy_score
from sklearn.linear_model import RidgeClassifier
from sklearn.svm import SVC
import joblib

# Load dataset
data = pd.read_csv("data/Crop_recommendation.csv")

# Separate features and target
X = data.drop("label", axis=1)
y = data["label"]

# Feature scaling
scaler = StandardScaler()
X_scaled = scaler.fit_transform(X)

# Split data
X_train, X_test, y_train, y_test = train_test_split(
    X_scaled, y, test_size=0.2, random_state=42
)

# --- HYBRID MODEL ---
ridge = RidgeClassifier(alpha=1.0)
svm = SVC(kernel='rbf', probability=True)

ridge.fit(X_train, y_train)

# For multi-class, decision_function gives (n_samples, n_classes)
ridge_train_scores = ridge.decision_function(X_train)
ridge_test_scores = ridge.decision_function(X_test)

# ✅ Convert to a single meaningful numeric feature per sample (e.g., max score)
ridge_train_feature = np.max(ridge_train_scores, axis=1).reshape(-1, 1)
ridge_test_feature = np.max(ridge_test_scores, axis=1).reshape(-1, 1)

# Combine with original features
X_train_hybrid = np.hstack((X_train, ridge_train_feature))
X_test_hybrid = np.hstack((X_test, ridge_test_feature))

# Train SVM on hybrid data
svm.fit(X_train_hybrid, y_train)
y_pred = svm.predict(X_test_hybrid)

# Evaluate
print("✅ Hybrid Model Accuracy:", accuracy_score(y_test, y_pred))

# Feature correlation analysis
corr = pd.DataFrame(X, columns=data.columns[:-1]).corr()
impact = corr['N'].abs().sort_values(ascending=False)
print("\nFeature impact (correlation-based):\n", impact)

# Save models
joblib.dump((ridge, svm, scaler), "hybrid_crop_model.pkl")
print("\n✅ Model training complete and saved as hybrid_crop_model.pkl")
