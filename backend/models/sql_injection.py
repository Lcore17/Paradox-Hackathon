import re
from sklearn.ensemble import RandomForestClassifier
from sklearn.feature_extraction.text import TfidfVectorizer
import joblib
import numpy as np

# A very simplified Random Forest for SQLi Detection
class SQLInjectionModel:
    def __init__(self):
        self.vectorizer = TfidfVectorizer()
        self.model = RandomForestClassifier(n_estimators=100, random_state=42)
        self.is_trained = False

        # Simple dummy dataset to train the model quickly on startup
        self.train_dummy_model()

    def train_dummy_model(self):
        # Normal vs malicious payloads
        X_train = [
            "1", "5", "user", "admin", "test@test.com", "John Doe",
            "1 OR 1=1", "' OR '1'='1", "DROP TABLE users;", "UNION SELECT * FROM passwords",
            "admin' --", "1; SELECT * FROM pg_tables"
        ]
        y_train = [0, 0, 0, 0, 0, 0, 1, 1, 1, 1, 1, 1]  # 0: Normal, 1: Malicious

        X_transformed = self.vectorizer.fit_transform(X_train)
        self.model.fit(X_transformed, y_train)
        self.is_trained = True

    def predict(self, payload: str) -> bool:
        """Returns True if malicious, False otherwise."""
        if not payload or not isinstance(payload, str):
            return False

        # Basic regex check as an additional feature
        sql_keywords = re.compile(r"(UNION|SELECT|INSERT|UPDATE|DELETE|DROP|--|;)", re.IGNORECASE)
        has_keywords = bool(sql_keywords.search(payload))

        # Model prediction
        X_test = self.vectorizer.transform([payload])
        prediction = self.model.predict(X_test)[0]

        # Combine model and heuristic
        return bool(prediction) or has_keywords

# Singleton instance
sql_model = SQLInjectionModel()
