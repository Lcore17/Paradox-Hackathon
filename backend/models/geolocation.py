import numpy as np
from sklearn.cluster import KMeans
from scipy.spatial.distance import cdist

class GeolocationModel:
    def __init__(self):
        self.model = KMeans(n_clusters=2, random_state=42)
        self.is_trained = False
        self.centers = None
        self.max_distance = 0
        self.train_dummy_model()

    def train_dummy_model(self):
        # Coordinates (lat, lon) for India (normal) and Europe (anomalous test)
        # e.g. India is approx (20.0, 77.0)
        # Europe is approx (48.0, 14.0)
        # US is approx (37.0, -95.0)

        # Simulating user's normal locations (India area)
        lat = np.random.normal(20.0, 2.0, 50)
        lon = np.random.normal(77.0, 2.0, 50)
        X_train = np.column_stack((lat, lon))

        self.model.fit(X_train)
        self.centers = self.model.cluster_centers_

        # Calculate max distance for normal threshold
        distances = cdist(X_train, self.centers, 'euclidean')
        self.max_distance = np.max(np.min(distances, axis=1))

        self.is_trained = True

    def predict(self, lat: float, lon: float) -> bool:
        """Returns True if location is anomalous, False otherwise."""
        X_test = np.array([[lat, lon]])
        distance = np.min(cdist(X_test, self.centers, 'euclidean'))

        # Threshold: if it's more than double the max normal distance
        return distance > (self.max_distance * 2)

# Singleton instance
geo_model = GeolocationModel()
