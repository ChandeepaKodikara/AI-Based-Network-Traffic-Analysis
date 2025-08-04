import pandas as pd
from sklearn.feature_extraction.text import CountVectorizer
from sklearn.ensemble import RandomForestClassifier
import pickle

# Load dataset
df = pd.read_csv("traffic_dataset.csv")

# Feature extraction
vectorizer = CountVectorizer()
X = vectorizer.fit_transform(df["log"])
y = df["label"]

# Train model
model = RandomForestClassifier()
model.fit(X, y)

# Save model and vectorizer
with open("model.pkl", "wb") as f:
    pickle.dump(model, f)
with open("vectorizer.pkl", "wb") as f:
    pickle.dump(vectorizer, f)

print("[✓] Model and vectorizer saved.")
