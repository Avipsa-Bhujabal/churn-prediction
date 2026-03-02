import pandas as pd
from sklearn.preprocessing import StandardScaler, OneHotEncoder
from src.logger import get_logger

logger = get_logger(__name__)

class FeatureEngineer:
    def __init__(self, numerical_cols: list, categorical_cols: list):
        self.numerical_cols = numerical_cols
        self.categorical_cols = categorical_cols
        
        self.scaler = StandardScaler()
        self.encoder = OneHotEncoder(drop='first', sparse_output=False, handle_unknown='ignore')
        self.existing_num_cols = []
        self.existing_cat_cols = []

    def fit_transform(self, df: pd.DataFrame, target_col: str):
        """
        Fits the transformer and returns engineered features and target.
        """
        logger.info("Fitting and transforming features manually without ColumnTransformer")
        try:
            X = df.drop(columns=[target_col])
            y = df[target_col]
            
            self.existing_num_cols = [col for col in self.numerical_cols if col in X.columns]
            self.existing_cat_cols = [col for col in self.categorical_cols if col in X.columns]
            
            features = []
            
            if self.existing_num_cols:
                scaled = self.scaler.fit_transform(X[self.existing_num_cols])
                scaled_df = pd.DataFrame(scaled, columns=self.existing_num_cols, index=X.index)
                features.append(scaled_df)
                
            if self.existing_cat_cols:
                encoded = self.encoder.fit_transform(X[self.existing_cat_cols])
                encoded_cols = self.encoder.get_feature_names_out(self.existing_cat_cols)
                encoded_df = pd.DataFrame(encoded, columns=encoded_cols, index=X.index)
                features.append(encoded_df)
                
            remainder_cols = [col for col in X.columns if col not in self.existing_num_cols and col not in self.existing_cat_cols]
            if remainder_cols:
                features.append(X[remainder_cols])
                
            if features:
                X_df = pd.concat(features, axis=1)
            else:
                X_df = X.copy()
                
            logger.info(f"Engineered features shape: {X_df.shape}")
            return X_df, y
            
        except Exception as e:
            logger.error(f"Error in feature engineering fit_transform: {e}")
            raise e

    def transform(self, df: pd.DataFrame):
        """
        Transforms features using the fitted objects.
        """
        logger.info("Transforming features manually")
        try:
            features = []
            
            if self.existing_num_cols:
                scaled = self.scaler.transform(df[self.existing_num_cols])
                scaled_df = pd.DataFrame(scaled, columns=self.existing_num_cols, index=df.index)
                features.append(scaled_df)
                
            if self.existing_cat_cols:
                encoded = self.encoder.transform(df[self.existing_cat_cols])
                encoded_cols = self.encoder.get_feature_names_out(self.existing_cat_cols)
                encoded_df = pd.DataFrame(encoded, columns=encoded_cols, index=df.index)
                features.append(encoded_df)
                
            remainder_cols = [col for col in df.columns if col not in self.existing_num_cols and col not in self.existing_cat_cols]
            if remainder_cols:
                features.append(df[remainder_cols])
                
            if features:
                X_df = pd.concat(features, axis=1)
            else:
                X_df = df.copy()
                
            return X_df
            
        except Exception as e:
            logger.error(f"Error in feature engineering transform: {e}")
            raise e
