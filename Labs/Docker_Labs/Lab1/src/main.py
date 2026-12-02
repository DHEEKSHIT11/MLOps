# Import necessary libraries
import json
import os

from sklearn.datasets import load_iris
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, classification_report
import joblib

# Settings come from environment variables so they can be changed with `docker run -e`
OUTPUT_DIR = os.environ.get('OUTPUT_DIR', 'output')
N_ESTIMATORS = int(os.environ.get('N_ESTIMATORS', 100))

if __name__ == '__main__':
    # Load the Iris dataset
    iris = load_iris()
    X, y = iris.data, iris.target

    # Split the data into training and testing sets
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

    # Train a Random Forest classifier
    model = RandomForestClassifier(n_estimators=N_ESTIMATORS, random_state=42)
    model.fit(X_train, y_train)

    # Evaluate on the test set
    y_pred = model.predict(X_test)
    accuracy = accuracy_score(y_test, y_pred)
    print(f"n_estimators: {N_ESTIMATORS}")
    print(f"Test accuracy: {accuracy:.4f}")
    print(classification_report(y_test, y_pred, target_names=iris.target_names))

    # Save the model and its metrics to the output folder (mount it as a volume
    # to keep them after the container exits)
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    joblib.dump(model, os.path.join(OUTPUT_DIR, 'iris_model.pkl'))
    with open(os.path.join(OUTPUT_DIR, 'metrics.json'), 'w') as f:
        json.dump({'n_estimators': N_ESTIMATORS, 'test_accuracy': round(accuracy, 4),
                   'test_samples': len(y_test)}, f, indent=2)

    print(f"The model training was successful. Saved to {OUTPUT_DIR}/")
