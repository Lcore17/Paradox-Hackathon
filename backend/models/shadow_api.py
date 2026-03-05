import numpy as np
from sklearn.cluster import DBSCAN

class ShadowAPIDiscoveryModel:
    def __init__(self):
        # We simulate the known documentations
        self.known_endpoints = {"/api/user", "/api/profile", "/api/payment", "/"}
        # For simplicity in testing, a simple rule-based or DBSCAN-based length clustering
        self.model = DBSCAN(eps=3, min_samples=2)
        self.is_trained = False

        self.train_dummy_model()

    def train_dummy_model(self):
        # We'll use lengths or character distributions for clustering endpoints
        lengths = np.array([len(ep) for ep in self.known_endpoints]).reshape(-1, 1)
        self.model.fit(lengths)
        self.is_trained = True

    def predict(self, endpoint: str) -> bool:
        """Returns True if it's a shadow API, False otherwise."""
        # Simple string matching against registered schema first
        if endpoint in self.known_endpoints or endpoint.startswith('/dashboard/'):
            return False

        # Simulating anomaly clustering
        # If the endpoint is completely new and doesn't fit standard patterns (e.g. debug/hidden paths)
        if "/debug" in endpoint or "/admin" in endpoint or "/test" in endpoint:
            return True

        return True # It's unknown, so flag it

# Singleton instance
shadow_api_model = ShadowAPIDiscoveryModel()
