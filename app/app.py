

from io import BytesIO

import joblib
import pandas as pd
import streamlit as st
from databricks.sdk import WorkspaceClient

# Model saved in the model_volume Unity Catalog volume.
# Update the catalog/schema if your volume lives elsewhere.
MODEL_PATH = "/Volumes/workspace/default/diabetes_project/diabetes_model.pkl"


@st.cache_resource
def load_model():
    # Databricks Apps cannot open /Volumes/... paths directly with open().
    # Download the file through the Databricks SDK Files API into memory,
    # then load it with joblib. Requires the volume to be added as an app
    # resource (model_volume, READ_VOLUME) in the app settings.
    w = WorkspaceClient()
    response = w.files.download(MODEL_PATH)
    return joblib.load(BytesIO(response.contents.read()))


model = load_model()

st.title("Diabetes Prediction App")
st.write("Enter the patient's details below, then click Predict.")

left, right = st.columns(2)

with left:
    pregnancies = st.number_input("Pregnancies", min_value=0, max_value=20, value=1, step=1)
    glucose = st.number_input("Glucose (mg/dL)", min_value=0.0, max_value=300.0, value=120.0, step=1.0)
    blood_pressure = st.number_input("Blood Pressure (mm Hg)", min_value=0.0, max_value=200.0, value=70.0, step=1.0)
    skin_thickness = st.number_input("Skin Thickness (mm)", min_value=0.0, max_value=110.0, value=20.0, step=1.0)

with right:
    insulin = st.number_input("Insulin (mu U/ml)", min_value=0.0, max_value=900.0, value=80.0, step=1.0)
    bmi = st.number_input("BMI", min_value=0.0, max_value=70.0, value=25.0, step=0.1)
    pedigree = st.number_input("Diabetes Pedigree Function", min_value=0.0, max_value=3.0, value=0.5, step=0.01)
    age = st.number_input("Age (years)", min_value=1, max_value=120, value=30, step=1)

if st.button("Predict", type="primary"):
    input_df = pd.DataFrame(
        [[pregnancies, glucose, blood_pressure, skin_thickness, insulin, bmi, pedigree, age]],
        columns=[
            "Pregnancies",
            "Glucose",
            "BloodPressure",
            "SkinThickness",
            "Insulin",
            "BMI",
            "DiabetesPedigreeFunction",
            "Age",
        ],
    )

    prediction = model.predict(input_df)[0]
    probability = model.predict_proba(input_df)[0][1]

    if prediction == 1:
        st.error(f"Prediction: Diabetic — probability of diabetes: {probability:.1%}")
    else:
        st.success(f"Prediction: Not Diabetic — probability of diabetes: {probability:.1%}")

    st.metric(label="Probability of diabetes", value=f"{probability:.1%}")
