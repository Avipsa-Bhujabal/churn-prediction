# Power BI Telco Churn Dashboard Guide

This guide provides instructions, DAX measures, and dashboard layout suggestions for importing the `.csv` files located in `analytics/data/` into Power BI.

## 1. Data Model Setup

1. Open Power BI Desktop and select **Get Data -> Text/CSV**.
2. Import the four tables generated in `analytics/data/`:
   - `fact_churn_predictions`
   - `dim_customers`
   - `dim_subscription_plan`
   - `dim_time`
3. Go to the **Model View** (relationships tab) and ensure the following 1-to-many (`1:*`) relationships exist with single cross filter direction:
   - `dim_customers[CustomerID]` (1) -> `fact_churn_predictions[CustomerID]` (*)
   - `dim_subscription_plan[PlanID]` (1) -> `fact_churn_predictions[PlanID]` (*)
   - `dim_time[DateKey]` (1) -> `fact_churn_predictions[PredictionDateKey]` (*)

## 2. DAX Measures

Create a new table called `_KeyMeasures` or place these inside `fact_churn_predictions`.

### Active Customers
```dax
Total Customers = DISTINCTCOUNT(fact_churn_predictions[CustomerID])
```

### High Risk Customer Count
```dax
High Risk Customers = 
CALCULATE(
    [Total Customers],
    fact_churn_predictions[RiskLevel] = "High Risk"
)
```

### Predicted Churn Rate
```dax
Predicted Churn Rate % = 
DIVIDE(
    [High Risk Customers],
    [Total Customers],
    0
)
```

### Average Churn Probability
```dax
Avg Churn Probability = AVERAGE(fact_churn_predictions[ChurnProbability])
```

### Actual Churn Rate (Historical)
```dax
Historical Churn Rate % = 
DIVIDE(
    SUM(fact_churn_predictions[ActualChurn]),
    [Total Customers],
    0
)
```

### Lost Revenue at Risk
```dax
Monthly Revenue at Risk = 
CALCULATE(
    SUM(fact_churn_predictions[MonthlyCharges]),
    fact_churn_predictions[RiskLevel] = "High Risk"
)
```

## 3. Dashboard Layout Recommendations

### Page 1: Executive Overview
**Ziel:** High-level summary of churn metrics and revenue risk.
- **KPI Cards (Top):** 
  - Total Customers
  - High Risk Customers
  - Predicted Churn Rate %
  - Monthly Revenue at Risk
- **Line Chart (Middle Left):** Monthly Churn Trend. 
  - *Axis:* `dim_time[Date]` / Hierarchy (Month/Year).
  - *Values:* `Predicted Churn Rate %` vs `Historical Churn Rate %`.
- **Donut Chart (Middle Right):** Risk Segmentation.
  - *Legend:* `fact_churn_predictions[RiskLevel]`.
  - *Values:* `Total Customers`.
- **Slicers (Left panel):** Contract Type, Internet Service, Gener.

### Page 2: Risk Segmentation & Feature Analysis
**Ziel:** Understand *why* customers are churning based on demographics and plans.
- **Bar Chart 1:** Churn Rate by Contract Type (`dim_subscription_plan[Contract]`).
- **Bar Chart 2:** Churn Rate by Tenure. Create a calculated column or grouping on `TenureMonths` (e.g., `< 1 Year`, `1-2 Years`, `> 2 Years`)
- **Matrix Visual:** 
  - *Rows:* `InternetService` -> `PaperlessBilling`.
  - *Values:* Total Customers, High Risk Customers, Predicted Churn Rate %.

### Page 3: Customer Drill-Through
**Ziel:** Identify specific customers for targeted retention campaigns.
- **Detailed Table:**
  - `CustomerID`
  - `TenureMonths`
  - `MonthlyCharges`
  - `RiskLevel`
  - `ChurnProbability` (Sort Descending)
- **Top N Filter:** Apply to the visual to show the top 100 highest probability customers.
