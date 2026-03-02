import pytest
import pandas as pd
import numpy as np
from src.preprocessing import DataPreprocessor

@pytest.fixture
def sample_data():
    return pd.DataFrame({
        'customerID': ['123', '456', '789'],
        'TotalCharges': ['100.0', '200.0', ' '],
        'Churn': ['Yes', 'No', 'No']
    })

def test_handle_missing_values(sample_data):
    preprocessor = DataPreprocessor()
    df_clean = preprocessor.handle_missing_values(sample_data)
    
    assert len(df_clean) == 2, "Should drop the row with empty TotalCharges (coerced to NaN)"
    assert 'TotalCharges' in df_clean.columns

def test_preprocess_pipeline(sample_data):
    preprocessor = DataPreprocessor()
    df_clean = preprocessor.preprocess(sample_data)
    
    assert 'customerID' not in df_clean.columns, "customerID should be dropped"
    assert df_clean['Churn'].iloc[0] == 1, "'Yes' should be mapped to 1"
    assert df_clean['Churn'].iloc[1] == 0, "'No' should be mapped to 0"
