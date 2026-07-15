import numpy as np


class NeuralNet:
    def __init__(self, input_size: int, hidden_size: int, num_classes: int, seed: int = 42):
        rng = np.random.default_rng(seed)
        self.W1 = rng.normal(0, 0.1, (input_size, hidden_size))
        self.b1 = np.zeros(hidden_size)
        self.W2 = rng.normal(0, 0.1, (hidden_size, num_classes))
        self.b2 = np.zeros(num_classes)

    def _relu(self, x):
        return np.maximum(0, x)

    def _relu_deriv(self, x):
        return (x > 0).astype(np.float32)

    def _softmax(self, x):
        x = x - np.max(x, axis=-1, keepdims=True)
        e = np.exp(x)
        return e / np.sum(e, axis=-1, keepdims=True)

    def forward(self, X):
        self.z1 = X @ self.W1 + self.b1
        self.a1 = self._relu(self.z1)
        self.z2 = self.a1 @ self.W2 + self.b2
        self.a2 = self._softmax(self.z2)
        return self.a2

    def backward(self, X, y_onehot, output, lr: float):
        m = X.shape[0]

        dz2 = output - y_onehot                      # (m, num_classes)
        dW2 = self.a1.T @ dz2 / m
        db2 = np.sum(dz2, axis=0) / m

        da1 = dz2 @ self.W2.T
        dz1 = da1 * self._relu_deriv(self.z1)
        dW1 = X.T @ dz1 / m
        db1 = np.sum(dz1, axis=0) / m

        self.W2 -= lr * dW2
        self.b2 -= lr * db2
        self.W1 -= lr * dW1
        self.b1 -= lr * db1

    def predict_proba(self, X):
        return self.forward(X)

    def to_dict(self):
        return {
            "W1": self.W1.tolist(), "b1": self.b1.tolist(),
            "W2": self.W2.tolist(), "b2": self.b2.tolist(),
        }

    @classmethod
    def from_dict(cls, d, input_size, hidden_size, num_classes):
        net = cls(input_size, hidden_size, num_classes)
        net.W1 = np.array(d["W1"], dtype=np.float32)
        net.b1 = np.array(d["b1"], dtype=np.float32)
        net.W2 = np.array(d["W2"], dtype=np.float32)
        net.b2 = np.array(d["b2"], dtype=np.float32)
        return net