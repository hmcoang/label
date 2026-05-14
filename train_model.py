from sklearn.datasets import load_iris
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score
import joblib

# Load dataset
iris = load_iris()

X = iris.data
y = iris.target

# Chia dữ liệu train/test
X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.2,
    random_state=42
)

# Tạo model
model = RandomForestClassifier()

# Train
model.fit(X_train, y_train)

# Dự đoán
y_pred = model.predict(X_test)

# Accuracy
acc = accuracy_score(y_test, y_pred)

print(f"Độ chính xác: {acc * 100:.2f}%")

# Lưu model
joblib.dump(model, "iris_model.pkl")

print("Đã lưu model!")