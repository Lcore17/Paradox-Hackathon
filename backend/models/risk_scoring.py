import numpy as np
from sklearn.linear_model import LogisticRegression

class RiskScoringModel:
    def __init__(self):
        self.model = LogisticRegression()
        self.is_trained = False
        self.train_dummy_model()

    def train_dummy_model(self):
        # Features: [attack_count, data_sensitivity (1-10), auth_required (0/1), anomalies_detected]

        # Low risk endpoints (e.g. /api/profile)
        # few attacks, low sensitivity, auth required, few anomalies
        low_risk = np.array([
            [0, 2, 1, 0], [1, 3, 1, 0], [0, 1, 1, 0], [2, 2, 1, 1]
        ])

        # High risk endpoints (e.g. /api/payment, /api/user with attacks)
        # many attacks, high sensitivity, auth not required or many anomalies
        high_risk = np.array([
            [50, 9, 1, 20], [10, 8, 1, 5], [100, 10, 0, 50], [20, 9, 1, 10]
        ])

        X_train = np.vstack((low_risk, high_risk))
        y_train = np.array([0, 0, 0, 0, 1, 1, 1, 1])  # 0: Low Risk, 1: High Risk

        self.model.fit(X_train, y_train)
        self.is_trained = True

    def predict_score(self, attack_count: int, sensitivity: int, auth_required: bool, anomalies: int) -> float:
        """Returns a probability (risk score) between 0 and 1."""
        X_test = np.array([[attack_count, sensitivity, int(auth_required), anomalies]])
        probability = self.model.predict_proba(X_test)[0][1] # prob of class 1 (high risk)
        return float(probability) * 100.0  # Percentage 0-100

# Singleton instance
risk_model = RiskScoringModel()
