import os
import yaml
import pickle
import pandas as pd
from src.logger import get_logger

logger = get_logger(__name__)

class ModelEvaluator:
    def __init__(self):
        with open("config/config.yaml", "r") as f:
            self.config = yaml.safe_load(f)
            
        try:
            model_path = os.path.join(self.config['model']['saved_model_path'], "model.pkl")
            preprocessor_path = os.path.join(self.config['model']['saved_model_path'], "preprocessor.pkl")
            
            with open(model_path, "rb") as f:
                self.model = pickle.load(f)
                
            with open(preprocessor_path, "rb") as f:
                self.feature_engineer = pickle.load(f)
                
            logger.info("Loaded model and preprocessor successfully.")
        except Exception as e:
            logger.error(f"Failed to load model or preprocessor: {e}")
            raise e

    def predict(self, input_data: dict) -> dict:
        """
        Takes raw dictionary input, preprocesses it, and predicts churn.
        Outputs { churn_probability: float, risk_level: str }
        """
        try:
            df = pd.DataFrame([input_data])
            
            # Map simple transforms if needed (like missing values theoretically)
            # Engineer features using the fitted preprocessor
            X = self.feature_engineer.transform(df)
            
            # Predict
            prob = self.model.predict_proba(X)[0][1]
            risk_level = "High Risk" if prob > 0.5 else "Low Risk"
            
            return {
                "churn_probability": float(prob),
                "risk_level": risk_level
            }
        except Exception as e:
            logger.error(f"Error during prediction: {e}")
            raise e
