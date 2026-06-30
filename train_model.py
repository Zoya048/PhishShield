import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
import joblib

# Load dataset
data = pd.read_csv("dataset/phishing.csv")

# Remove the Index column if it exists
if "Index" in data.columns:
    data = data.drop("Index", axis=1)

# Last column is the target (Result)
X = data.iloc[:, :-1]
y = data.iloc[:, -1]

# Split the dataset
X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.2,
    random_state=42
)

# Train the model
model = RandomForestClassifier(random_state=42)
model.fit(X_train, y_train)

# Check accuracy
accuracy = model.score(X_test, y_test)
print(f"Model Accuracy: {accuracy * 100:.2f}%")

# Save the model
joblib.dump(model, "models/phishing_model.pkl")

print("Model trained successfully.")
print("Model saved as models/phishing_model.pkl")