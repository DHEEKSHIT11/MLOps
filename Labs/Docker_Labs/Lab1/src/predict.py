# Load the saved model and predict the species for a few flowers
import os
import sys

import joblib

OUTPUT_DIR = os.environ.get('OUTPUT_DIR', 'output')
SPECIES = ['setosa', 'versicolor', 'virginica']

if __name__ == '__main__':
    model_path = os.path.join(OUTPUT_DIR, 'iris_model.pkl')
    if not os.path.exists(model_path):
        sys.exit(f"No model at {model_path}. Run training first with the same volume mounted.")
    model = joblib.load(model_path)

    # sepal length, sepal width, petal length, petal width (cm)
    samples = [[5.1, 3.5, 1.4, 0.2], [5.9, 3.0, 4.2, 1.5], [6.7, 3.0, 5.2, 2.3]]
    for sample, label in zip(samples, model.predict(samples)):
        print(f"{sample} -> {SPECIES[label]}")
