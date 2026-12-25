import os
import joblib
import pandas as pd
from flask import Flask, jsonify, render_template, request

app = Flask(__name__)

# Load the trained model
MODEL_PATH = os.path.join(
    os.path.dirname(__file__),
    "best_titanic_model.pkl"
)

model = joblib.load(MODEL_PATH)


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/predict", methods=["POST"])
def predict():

    data = request.get_json(silent=True) or {}
    errors = []

    # Pclass
    try:
        pclass = int(data.get("Pclass"))
        if pclass not in (1, 2, 3):
            errors.append("Pclass must be 1, 2, or 3.")
    except (TypeError, ValueError):
        errors.append("Please select a valid Pclass.")

    # Sex
    sex = str(data.get("Sex", "")).strip().lower()
    if sex not in ("male", "female"):
        errors.append("Sex must be male or female.")

    # Age
    try:
        age = float(data.get("Age"))
        if age < 0 or age > 120:
            errors.append("Age must be between 0 and 120.")
    except (TypeError, ValueError):
        errors.append("Please enter a valid Age.")

    # SibSp
    try:
        sibsp = int(data.get("SibSp"))
        if sibsp < 0:
            errors.append("SibSp cannot be negative.")
    except (TypeError, ValueError):
        errors.append("Please enter a valid SibSp.")

    # Parch
    try:
        parch = int(data.get("Parch"))
        if parch < 0:
            errors.append("Parch cannot be negative.")
    except (TypeError, ValueError):
        errors.append("Please enter a valid Parch.")

    # Fare
    try:
        fare = float(data.get("Fare"))
        if fare < 0:
            errors.append("Fare cannot be negative.")
    except (TypeError, ValueError):
        errors.append("Please enter a valid Fare.")

    # Embarked
    embarked = str(data.get("Embarked", "")).strip().upper()
    if embarked not in ("C", "Q", "S"):
        errors.append("Embarked must be C, Q, or S.")

    if errors:
        return jsonify({"errors": errors}), 400

    # Prepare input data
    input_data = pd.DataFrame([{
        "Pclass": pclass,
        "Sex": sex,
        "Age": age,
        "SibSp": sibsp,
        "Parch": parch,
        "Fare": fare,
        "Embarked": embarked
    }])

    # Make prediction
    prediction = model.predict(input_data)[0]

    label = "Survived" if int(prediction) == 1 else "Did Not Survive"

    return jsonify({
        "prediction": int(prediction),
        "label": label
    })


if __name__ == "__main__":
    app.run(debug=True)