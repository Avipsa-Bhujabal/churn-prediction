-- Power BI Star Schema for Customer Churn Analytics

-- 1. Date Dimension
CREATE TABLE dim_time (
    DateKey INT PRIMARY KEY,
    Date DATE,
    Year INT,
    Quarter INT,
    Month INT,
    MonthName VARCHAR(20),
    Day INT,
    DayOfWeek INT,
    DayName VARCHAR(20),
    IsWeekend BOOLEAN
);

-- 2. Customer Dimension
CREATE TABLE dim_customers (
    CustomerID VARCHAR(50) PRIMARY KEY,
    Gender VARCHAR(10),
    SeniorCitizen BOOLEAN,
    Partner VARCHAR(5),
    Dependents VARCHAR(5),
    MultipleLines VARCHAR(20)
);

-- 3. Subscription Plan Dimension
CREATE TABLE dim_subscription_plan (
    PlanID INT PRIMARY KEY,
    InternetService VARCHAR(20),
    OnlineSecurity VARCHAR(25),
    OnlineBackup VARCHAR(25),
    DeviceProtection VARCHAR(25),
    TechSupport VARCHAR(25),
    StreamingTV VARCHAR(25),
    StreamingMovies VARCHAR(25),
    Contract VARCHAR(20),
    PaperlessBilling VARCHAR(5),
    PaymentMethod VARCHAR(50)
);

-- 4. Churn Predictions Fact Table
CREATE TABLE fact_churn_predictions (
    PredictionID VARCHAR(50) PRIMARY KEY,
    CustomerID VARCHAR(50),
    PlanID INT,
    PredictionDateKey INT,
    TenureMonths INT,
    MonthlyCharges DECIMAL(10, 2),
    TotalCharges DECIMAL(10, 2),
    ChurnProbability DECIMAL(5, 4),
    RiskLevel VARCHAR(20),
    ActualChurn INT, -- 1 for Yes, 0 for No (if historical data)
    
    -- Foreign Keys
    FOREIGN KEY (CustomerID) REFERENCES dim_customers(CustomerID),
    FOREIGN KEY (PlanID) REFERENCES dim_subscription_plan(PlanID),
    FOREIGN KEY (PredictionDateKey) REFERENCES dim_time(DateKey)
);
