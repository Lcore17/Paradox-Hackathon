import numpy as np

# A simplified fallback for LSTM for the hackathon/demo.
# Full LSTM sequence modeling is complex to stand up without a large dataset.
# We'll simulate sequence anomaly detection by checking time intervals.
class TimeBasedAttackModel:
    def __init__(self):
        self.is_trained = False
        self.train_dummy_model()

    def train_dummy_model(self):
        # Normal intervals: bursty (seconds apart) or rare (hours apart)
        # Attack intervals (stealth): exactly 10 minutes apart, consistent
        self.is_trained = True

    def predict(self, timestamps: list[float]) -> bool:
        """Returns True if a slow stealth pattern is detected, False otherwise."""
        if len(timestamps) < 3:
            return False

        # Calculate intervals
        intervals = [timestamps[i] - timestamps[i-1] for i in range(1, len(timestamps))]

        # If standard deviation of intervals is very low, it implies automated stealth scanning
        # E.g., exactly 600s (10 min) apart
        std_dev = np.std(intervals)
        mean_interval = np.mean(intervals)

        # High mean interval (e.g. > 5 mins) and very low variance means stealth script
        if mean_interval > 300 and std_dev < 5:
            return True

        return False

# Singleton instance
time_based_model = TimeBasedAttackModel()
