# Customer Churn Prediction Project

This is an end-to-end production-ready customer churn prediction application. It trains three models (Logistic Regression, Random Forest, and XGBoost), tracks parameters and metrics with MLflow, stores data securely in an SQLite database, and exposes the prediction engine via a Streamlit user interface.

## Project Structure

```text
├── app
│   └── streamlit_app.py        # Streamlit user interface mapping inputs to the model
├── config
│   └── config.yaml             # Configurations for models, features, and db
├── data
│   └── churn_data.db           # SQLite database holding tables (generated)
├── models                      # Saved model artifacts (generated)
├── src
│   ├── data_ingestion.py       # Interacts with SQLite for loading/saving
│   ├── evaluate.py             # Inference functions formatting data for prediction
│   ├── feature_engineering.py  # Preprocessor (scaling, OHE) operations
│   ├── logger.py               # Custom logging utility
│   ├── preprocessing.py        # Dealing with null values, mapped specific values
│   └── train.py                # Runs experimentation and writes to MLflow
├── tests                       # Unit tests
├── Dockerfile                  # Container instructions
├── README.md                   # This file
├── requirements.txt            # Library dependencies
└── setup.py                    # Package mappings
```

## Architecture Diagram

```mermaid
graph TD
    A[Raw Data CSV] -->|Data Ingestion| B[(SQLite Database)]
    B --> C(Preprocessing)
    C --> D(Feature Engineering)
    D --> E{Model Training}
    E -->|Tracking| F[MLflow]
    E -->|Model & Preprocessor| G[Saved Artifacts]
    H[Streamlit UI] -->|User Input| I(Evaluate Module)
    G --> I
    I -->|Churn Prediction| H
```

## Setup and Installation

### Local Setup
1. Clone the repository and navigate inside the project folder.
2. Install Python dependencies:
   ```bash
   pip install -r requirements.txt
   pip install -e .
   ```
3. Update `config/config.yaml` to point to the correct source dataset or ingest it via `src/data_ingestion.py`.
4. Run the training script to populate SQLite, perform tracking on MLflow, and save a model.
   ```bash
   python src/train.py
   ```
5. View experiment statistics using MLflow:
   ```bash
   mlflow ui
   ```
6. Start the web application:
   ```bash
   streamlit run app/streamlit_app.py
   ```

### Docker
1. Build the Docker image:
   ```bash
   docker build -t churn_predictor .
   ```
2. Run the application:
   ```bash
   docker run -p 8501:8501 churn_predictor
   ```
