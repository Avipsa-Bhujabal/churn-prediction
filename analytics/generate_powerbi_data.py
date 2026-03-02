import os
import sys
import yaml
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import sqlite3

# Add root folder to sys_path to allow absolute imports
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
from src.evaluate import ModelEvaluator

def generate_powerbi_data():
    """Reads existing data, runs inference, and separates into star schema CSVs for Power BI."""
    print("Initializing mapping to Power BI Star Schema...")
    
    # Paths
    os.makedirs('analytics/data', exist_ok=True)
    db_path = 'data/churn_data.db' # SQLite db from standard training
    
    if not os.path.exists(db_path):
        print(f"Error: Could not find database at {db_path}. Run training pipeline first.")
        return

    # Load Base Data
    conn = sqlite3.connect(db_path)
    df = pd.read_sql_query("SELECT * FROM customers", conn)
    conn.close()
    
    # Initialize Model for inference
    print("Loading ML model for inference...")
    evaluator = ModelEvaluator()
    
    # 1. dim_customers
    print("Generating dim_customers...")
    dim_customers = df[['customerID', 'gender', 'SeniorCitizen', 'Partner', 'Dependents', 'MultipleLines']].copy()
    dim_customers.rename(columns={'customerID': 'CustomerID', 'gender': 'Gender'}, inplace=True)
    dim_customers.to_csv('analytics/data/dim_customers.csv', index=False)

    # 2. dim_subscription_plan
    print("Generating dim_subscription_plan...")
    plan_cols = ['InternetService', 'OnlineSecurity', 'OnlineBackup', 'DeviceProtection', 
                 'TechSupport', 'StreamingTV', 'StreamingMovies', 'Contract', 
                 'PaperlessBilling', 'PaymentMethod']
    
    # Get unique combinations of plan attributes to form a dimension table
    dim_subscription_plan = df[plan_cols].drop_duplicates().reset_index(drop=True)
    dim_subscription_plan.insert(0, 'PlanID', range(1, len(dim_subscription_plan) + 1))
    dim_subscription_plan.to_csv('analytics/data/dim_subscription_plan.csv', index=False)
    
    # Map PlanID back to original dataframe for fact table joining
    df_merged = df.merge(dim_subscription_plan, on=plan_cols, how='left')

    # 3. dim_time 
    print("Generating dim_time...")
    # Generating 30 days of prior dates just for sample dashboard reporting
    base_date = datetime.today()
    dates = [base_date - timedelta(days=x) for x in range(30)]
    
    dim_time_list = []
    for d in dates:
        dim_time_list.append({
            'DateKey': int(d.strftime('%Y%m%d')),
            'Date': d.strftime('%Y-%m-%d'),
            'Year': d.year,
            'Quarter': (d.month - 1) // 3 + 1,
            'Month': d.month,
            'MonthName': d.strftime('%B'),
            'Day': d.day,
            'DayOfWeek': d.weekday() + 1,
            'DayName': d.strftime('%A'),
            'IsWeekend': d.weekday() >= 5
        })
    dim_time = pd.DataFrame(dim_time_list)
    dim_time.to_csv('analytics/data/dim_time.csv', index=False)

    # 4. fact_churn_predictions
    print("Generating fact_churn_predictions...")
    fact_list = []
    
    # Distribute dates randomly across the dataset to simulate historical predictions
    date_keys = dim_time['DateKey'].tolist()
    
    for idx, row in df_merged.iterrows():
        # Predict using dictionary input for our custom Evaluator class
        input_data = row.to_dict()
        try:
            # The evaluator handles preprocessing under the hood
            result = evaluator.predict(input_data)
            prob = result['churn_probability']
            risk = result['risk_level']
        except Exception as e:
            # Fallback for null rows / unsupported data types in some samples
            prob = 0.0
            risk = "Unknown"
        
        # Map TotalCharges missing values back to numeric so PowerBI doesn't read as string
        total_charges = pd.to_numeric(row.get('TotalCharges'), errors='coerce')
        if pd.isna(total_charges):
            total_charges = 0.0
            
        # Map churn to int
        actual_churn = 1 if row.get('Churn') == 'Yes' else 0

        # Construct fact record
        fact_record = {
            'PredictionID': f"PRD_{idx}",
            'CustomerID': row['customerID'],
            'PlanID': row['PlanID'],
            'PredictionDateKey': np.random.choice(date_keys),
            'TenureMonths': row.get('tenure', 0),
            'MonthlyCharges': float(row.get('MonthlyCharges', 0.0)),
            'TotalCharges': float(total_charges),
            'ChurnProbability': round(prob, 4),
            'RiskLevel': risk,
            'ActualChurn': actual_churn
        }
        fact_list.append(fact_record)
        
        if idx % 1000 == 0 and idx > 0:
            print(f"Processed {idx} predictions...")

    fact_churn_predictions = pd.DataFrame(fact_list)
    fact_churn_predictions.to_csv('analytics/data/fact_churn_predictions.csv', index=False)
    
    print("Star Schema CSV generation complete. Power BI data is ready in analytics/data/.")

if __name__ == "__main__":
    generate_powerbi_data()
