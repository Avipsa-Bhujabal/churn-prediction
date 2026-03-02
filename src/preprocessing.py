import pandas as pd
import numpy as np
from src.logger import get_logger

logger = get_logger(__name__)

class DataPreprocessor:
    def __init__(self):
        pass

    def handle_missing_values(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Fills or drops missing values. Specific to Telco Churn dataset conventionally.
        """
        logger.info("Handling missing values")
        try:
            # Handle TotalCharges if it's imported as object instead of float (common in Telco dataset)
            if 'TotalCharges' in df.columns:
                df['TotalCharges'] = pd.to_numeric(df['TotalCharges'], errors='coerce')
                
            # Drop na values which usually affect < 0.2% of data in this column
            df.dropna(inplace=True)
            logger.info(f"Dataset shape after dropping missing values: {df.shape}")
            return df
        except Exception as e:
            logger.error(f"Error handling missing values: {e}")
            raise e

    def preprocess(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Executes the entire preprocessing pipeline.
        """
        logger.info("Starting preprocessing pipeline")
        try:
            # Drop unique identifiers that are not predictive
            if 'customerID' in df.columns:
                df = df.drop(columns=['customerID'])
                
            df = self.handle_missing_values(df)
            
            # Map target variable
            if 'Churn' in df.columns:
                df['Churn'] = df['Churn'].map({'Yes': 1, 'No': 0})
            
            logger.info("Preprocessing complete.")
            return df
        except Exception as e:
            logger.error(f"Error in preprocessing: {e}")
            raise e
