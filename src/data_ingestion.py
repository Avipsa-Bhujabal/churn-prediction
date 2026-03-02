import os
import sys
import pandas as pd
from sqlalchemy import create_engine
from src.logger import get_logger

logger = get_logger(__name__)

class DataIngestion:
    def __init__(self, db_path: str, table_name: str):
        self.db_path = db_path
        self.table_name = table_name

    def ingest_data(self, csv_file_path: str) -> None:
        """
        Reads data from a CSV file and loads it into an SQLite database.
        """
        logger.info(f"Starting data ingestion from {csv_file_path}")
        try:
            # Create data directory if it doesn't exist (from config db path)
            os.makedirs('data', exist_ok=True)
            
            # Read CSV
            df = pd.read_csv(csv_file_path)
            logger.info(f"Read dataset with shape {df.shape}")

            # Store in SQLite
            engine = create_engine(self.db_path)
            df.to_sql(self.table_name, engine, if_exists='replace', index=False)
            logger.info(f"Stored data in SQLite table '{self.table_name}' at {self.db_path}")

        except Exception as e:
            logger.error(f"Error occurred during data ingestion: {e}")
            raise e
            
    def load_data(self) -> pd.DataFrame:
        """
        Loads data from the SQLite database.
        """
        logger.info(f"Loading data from SQLite table '{self.table_name}'")
        try:
            engine = create_engine(self.db_path)
            df = pd.read_sql_table(self.table_name, engine)
            logger.info(f"Loaded dataset from SQLite with shape {df.shape}")
            return df
        except Exception as e:
            logger.error(f"Error occurred during data loading: {e}")
            raise e

if __name__ == "__main__":
    import yaml
    with open("config/config.yaml", "r") as f:
        config = yaml.safe_load(f)
    
    # Needs a sample CSV to ingest. We will simulate this later or require user to provide it.
    di = DataIngestion(config['data']['db_path'], config['data']['table_name'])
    di.ingest_data("c:/Users/DELL/.gemini/antigravity/playground/ionized-belt/data/Telco-Customer-Churn.csv")
