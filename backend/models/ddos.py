import time
import numpy as np
from sklearn.ensemble import IsolationForest

class DDoSAnomalyModel:
    def __init__(self):
        self.model = IsolationForest(contamination=0.1, random_state=42)
        self.is_trained = False
        self.train_dummy_model()

    def train_dummy_model(self):
        # Simulate request rates (requests per window)
        # Normal: 10-100 req/window
        normal_traffic = np.random.randint(10, 100, size=(100, 1))
        # Anomalies: >500 req/window
        attack_traffic = np.random.randint(500, 1000, size=(10, 1))

        X_train = np.vstack((normal_traffic, attack_traffic))
        self.model.fit(X_train)
        self.is_trained = True

    def predict(self, requests_per_window: int) -> bool:
        """Returns True if anomalous (DDoS/Flooding), False otherwise."""
        X_test = np.array([[requests_per_window]])
        prediction = self.model.predict(X_test)[0]

        # Isolation forest returns -1 for anomalies, 1 for normal
        return prediction == -1

# Singleton instance
ddos_model = DDoSAnomalyModel()
