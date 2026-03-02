import os
import yaml
import mlflow
import pickle
from sklearn.model_selection import train_test_split
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier
from xgboost import XGBClassifier
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score, roc_auc_score
from src.logger import get_logger
from src.data_ingestion import DataIngestion
from src.preprocessing import DataPreprocessor
from src.feature_engineering import FeatureEngineer

logger = get_logger(__name__)

def evaluate_metrics(y_true, y_pred, y_pred_proba):
    return {
        "accuracy": accuracy_score(y_true, y_pred),
        "precision": precision_score(y_true, y_pred),
        "recall": recall_score(y_true, y_pred),
        "f1": f1_score(y_true, y_pred),
        "roc_auc": roc_auc_score(y_true, y_pred_proba)
    }

def train_model():
    """Trains LR, RF, and XGBoost models and logs with MLflow."""
    try:
        # Load config
        with open("config/config.yaml", "r") as f:
            config = yaml.safe_load(f)

        db_path = config['data']['db_path']
        table_name = config['data']['table_name']
        target_col = config['data']['target_col']
        num_cols = config['features']['numerical_cols']
        cat_cols = config['features']['categorical_cols']
        exp_name = config['model']['experiment_name']
        
        # Load and preprocess data
        logger.info("Initializing pipeline components")
        ingestion = DataIngestion(db_path, table_name)
        df = ingestion.load_data()
        
        preprocessor = DataPreprocessor()
        df_clean = preprocessor.preprocess(df)
        
        engineer = FeatureEngineer(num_cols, cat_cols)
        X, y = engineer.fit_transform(df_clean, target_col='Churn') # target mapped to 'Churn' in preprocessing
        
        # Save preprocessor for later inference
        os.makedirs(config['model']['saved_model_path'], exist_ok=True)
        with open(os.path.join(config['model']['saved_model_path'], "preprocessor.pkl"), "wb") as f:
            pickle.dump(engineer, f)

        X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

        # Initialize MLflow
        mlflow.set_experiment(exp_name)
        
        models = {
            "Logistic Regression": LogisticRegression(random_state=42),
            "Random Forest": RandomForestClassifier(random_state=42),
            "XGBoost": XGBClassifier(use_label_encoder=False, eval_metric='logloss', random_state=42)
        }

        best_model_name = ""
        best_f1 = 0
        best_model = None

        for model_name, model in models.items():
            with mlflow.start_run(run_name=model_name):
                logger.info(f"Training {model_name}...")
                model.fit(X_train, y_train)
                
                y_pred = model.predict(X_test)
                y_pred_proba = model.predict_proba(X_test)[:, 1]
                
                metrics = evaluate_metrics(y_test, y_pred, y_pred_proba)
                
                # Log to MLflow
                mlflow.log_params(model.get_params())
                mlflow.log_metrics(metrics)
                mlflow.sklearn.log_model(model, "model")
                
                logger.info(f"{model_name} metrics: {metrics}")

                if metrics['f1'] > best_f1:
                    best_f1 = metrics['f1']
                    best_model_name = model_name
                    best_model = model

        logger.info(f"Best model based on F1 Score: {best_model_name} with F1: {best_f1}")
        
        # Save best model to disk for easy use in Streamlit
        with open(os.path.join(config['model']['saved_model_path'], "model.pkl"), "wb") as f:
            pickle.dump(best_model, f)
            
        logger.info("Training pipeline completed successfully.")

    except Exception as e:
        logger.error(f"Error in training pipeline: {e}")
        raise e

if __name__ == "__main__":
    train_model()
