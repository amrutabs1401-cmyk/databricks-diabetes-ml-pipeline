Databricks Diabetes ML Pipeline
A diabetes prediction project on Databricks. It prepares patient data into Delta tables, scores it with a scikit-learn model, visualizes the results in a Databricks dashboard, and serves single-patient predictions through a Streamlit app.
Live app: https://diabetes-prediction-app-7474647190923275.aws.databricksapps.com (Databricks Apps require sign-in, so you may need access to the workspace.)
For learning and demonstration only. This is not a medical diagnostic tool.
Features
Data preparation from a raw table into a curated Delta table
Batch scoring with a saved scikit-learn pipeline
Analytics dashboard over the predictions
Streamlit app showing the predicted class and probability
Security headers and Origin checks for the app
Tech Stack
Area
Technology
Platform
Databricks (Notebooks, Unity Catalog, Volumes, Apps, Dashboards)
Storage
Delta Lake
Processing
PySpark, pandas, Spark SQL
Machine learning
scikit-learn (Random Forest), joblib
App
Streamlit, Starlette middleware, Databricks SDK

Architecture
```mermaid
flowchart LR
    CSV[Patient CSV data] --> VOL[(Unity Catalog volume<br/>diabetes_project)]
    VOL -.->|loading step not in repo| RAW[(diabetes_raw)]
    RAW --> PREP[01_Data_Prep]
    PREP --> CUR[(diabetes_prepared)]
    CUR --> SCORE[02_Model<br/>batch scoring]
    MODEL[[diabetes_model.pkl<br/>in volume]] --> SCORE
    SCORE --> PRED[(diabetes_prediction)]
    PRED --> DASH[Databricks dashboard]
    USER([User]) --> SEC[Security middleware]
    SEC --> APP[Streamlit app]
    MODEL --> APP
    APP --> USER
```

All tables are in workspace.default.
Repository Structure
.
├── app/
│   ├── app.py               # Streamlit UI and prediction logic
│   ├── server.py            # Entry point; adds security middleware
│   ├── security.py          # Security headers and Origin checks
│   ├── app_diagnostics.py   # Optional crash/hang diagnostics (not imported by the app)
│   ├── app.yaml             # Databricks Apps run command
│   ├── manifest.yaml        # App manifest
│   ├── requirements.txt
│   └── constraints.txt
├── dashboard/               # Dashboard definition (.json) and PDF snapshot
├── model/                   # Trained model (.pkl)
├── notebook/
│   ├── 01_Data_Prep.ipynb
│   └──  02_Model.ipynb      # File name starts with a space
├── pipeline/
│   ├── 00_Data_Ingestion.py # Placeholder (currently empty)
│   └── Diabetes.ipynb       # Volume file copy and raw table checks
├── testing data/            # Two synthetic sets, 250 rows each
└── training data/           # diabetes.csv, 15,000 rows
Data and Model
The CSV files contain PatientID, eight input features and a Diabetic label.
Feature (dataset)
App field
Pregnancies
Pregnancies
PlasmaGlucose
Glucose (mg/dL)
DiastolicBloodPressure
Blood Pressure (mm Hg)
TricepsThickness
Skin Thickness (mm)
SerumInsulin
Insulin (mu U/ml)
BMI
BMI
DiabetesPedigree
Diabetes Pedigree Function
Age
Age (years)

The saved model is a scikit-learn Pipeline (serialized with version 1.6.1):
StandardScaler on the first seven features
OneHotEncoder on Age
RandomForestClassifier with 100 trees (the step is named logregressor)
The model selects features by position, so keep the column order shown above. The training code is not included in this repository.
Setup
Prerequisites
A Databricks workspace with Unity Catalog and permission to create tables, volumes and apps
1. Get the code
Clone this repository into a Databricks Git folder, or locally:
git clone https://github.com/Ambika1794/databricks-diabetes-ml-pipeline-project.git
2. Create the volume and upload files
CREATE VOLUME IF NOT EXISTS workspace.default.diabetes_project;
Upload these to the volume:
testing data/synthetic_diabetes.csv
model/diabetes_model (1).pkl, renamed to diabetes_model.pkl
3. Create the raw table
CREATE OR REPLACE TABLE workspace.default.diabetes_raw AS
SELECT * FROM read_files(
  '/Volumes/workspace/default/diabetes_project/synthetic_diabetes.csv',
  format => 'csv',
  header => true
);
4. Run the notebooks
Use compute with scikit-learn 1.6.1 (%pip install scikit-learn==1.6.1).
notebook/01_Data_Prep.ipynb writes diabetes_prepared.
notebook/ 02_Model.ipynb writes diabetes_prediction.
Both tables are overwritten on each run.
5. Import the dashboard
In Dashboards, import the .json file from dashboard/, attach a SQL warehouse and publish.
6. Deploy the app
In Compute > Apps, create a custom app.
Add the diabetes_project volume as an app resource with Can read permission.
Set scikit-learn==1.6.1 in your deployment copy of requirements.txt to match the model.
Deploy from the app/ folder.
If you use a different catalog or schema, update MODEL_PATH in app/app.py and the table names in the notebooks and dashboard.
Run locally (optional)
With Databricks authentication configured and the model uploaded:
cd app
pip install -r requirements.txt scikit-learn==1.6.1
streamlit run server.py
App
Enter the eight patient measurements.
Click Predict.
View Diabetic or Not Diabetic and the probability of diabetes.
The app downloads the model from the volume with the Databricks SDK and caches it.
security.py adds Content-Security-Policy and related headers, and rejects state-changing requests and WebSocket connections from disallowed origins. Set ALLOWED_ORIGINS (comma-separated) to allow additional ones. Login and TLS are handled by the Databricks Apps proxy.
Dashboard
Diabetes Prediction Analytics reads from workspace.default.diabetes_prediction.
Counters: total patients, predicted diabetic, predicted non-diabetic
Charts: prediction distribution (donut), predictions by age group (stacked bar), BMI vs plasma glucose (scatter)
Filters: predicted outcome, age group, BMI category
