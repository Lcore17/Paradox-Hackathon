import networkx as nx

class DependencyAttackModel:
    def __init__(self):
        self.graph = nx.DiGraph()
        self.is_trained = False
        self.train_dummy_model()

    def train_dummy_model(self):
        # Build the initial known dependency graph of services
        # e.g. Frontend -> Auth -> Payment -> DB
        self.graph.add_edge("frontend", "/api/auth")
        self.graph.add_edge("/api/auth", "/api/payment")
        self.graph.add_edge("/api/payment", "db")
        self.graph.add_edge("frontend", "/api/user")
        self.graph.add_edge("/api/user", "db")

        # Calculate centrality/importance
        self.centrality = nx.degree_centrality(self.graph)
        self.is_trained = True

    def predict_risk_propagation(self, compromised_api: str) -> list:
        """Returns a list of downstream APIs at risk."""
        if compromised_api not in self.graph:
            return []

        # Find all descendants (APIs that rely on the compromised API)
        at_risk = list(nx.descendants(self.graph, compromised_api))
        return at_risk

# Singleton instance
dependency_model = DependencyAttackModel()
