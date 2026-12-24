import joblib
import pandas as pd
from flask import Flask, render_template, request

app = Flask(__name__)

# Exact feature names and order used during training
FEATURE_NAMES = [
    "SepalLengthCm",
    "SepalWidthCm",
    "PetalLengthCm",
    "PetalWidthCm",
]

# Load the pre-trained Decision Tree model once when the app starts
model = joblib.load("iris_model.pkl")


@app.route("/", methods=["GET", "POST"])
def index():
    prediction = None
    error = None
    values = {name: "" for name in FEATURE_NAMES}

    if request.method == "POST":
        parsed_values = []

        for name in FEATURE_NAMES:
            raw_value = request.form.get(name, "").strip()
            values[name] = raw_value

            if raw_value == "":
                error = f"Please enter a value for {name}."
                break

            try:
                parsed_values.append(float(raw_value))
            except ValueError:
                error = f"Invalid number for {name}. Please enter a valid numeric value."
                break

        if error is None:
            input_df = pd.DataFrame([parsed_values], columns=FEATURE_NAMES)
            result = model.predict(input_df)[0]
            prediction = str(result)

    return render_template(
        "index.html",
        values=values,
        prediction=prediction,
        error=error,
    )


if __name__ == "__main__":
    app.run(debug=True)