# Sales Analytics & Forecasting App

## Project Overview

Sales Analytics & Forecasting App is a Streamlit dashboard for exploring sales performance, identifying business insights, and forecasting future revenue from CSV or XLSX sales data.

The app can run with the default dataset in `dataset/train.csv` or with a file uploaded by the user.

## Main Features

- Upload CSV/XLSX sales data
- Sidebar column mapping for flexible datasets
- Interactive filters by date range, region, category, and segment
- Data validation and simple cleaning
- Sales KPI dashboard
- Monthly revenue and order trend analysis
- Product, category, and sub-category analysis
- Region, segment, state, and city analysis
- Revenue forecasting with machine learning
- Model comparison for forecasting baseline selection
- Forecast interpretation and evaluation metrics
- Simple monthly anomaly detection
- Business recommendations generated from the data
- Download cleaned data, forecast results, and insight summary

## Tech Stack

- Python
- Streamlit
- Pandas
- NumPy
- Plotly
- Scikit-learn
- OpenPyXL

## Dataset

Default dataset path:

```text
dataset/train.csv
```

Expected columns in the default dataset:

```text
Row ID, Order ID, Order Date, Ship Date, Ship Mode, Customer ID,
Customer Name, Segment, Country, City, State, Postal Code, Region,
Product ID, Category, Sub-Category, Product Name, Sales
```

The dataset does not contain a `Quantity` or `Profit` column. Quantity is optional, and profit analysis is intentionally not included.

## Project Pipeline

1. Load default dataset or uploaded file
2. Map dataset columns from the sidebar
3. Validate required columns
4. Clean sales data
5. Apply interactive filters
6. Calculate KPIs and aggregations
7. Analyze product, category, region, and segment performance
8. Aggregate monthly revenue
9. Forecast future revenue
10. Detect revenue anomalies
11. Generate business recommendations
12. Export cleaned data and insights

## Folder Structure

```text
salesAnalytics-forecastingApps/
  app.py
  requirements.txt
  README.md
  dataset/
    train.csv
  notebooks/
    01_data_understanding.ipynb
    02_data_cleaning_eda.ipynb
    03_forecasting_model.ipynb
  src/
    data_loader.py
    preprocessing.py
    analysis.py
    forecasting.py
    recommendation.py
    utils.py
```

## Notebooks

The notebooks are not required by the Streamlit app at runtime. They are included for portfolio documentation, data exploration, cleaning validation, and forecasting experiments.

- `01_data_understanding.ipynb`: dataset structure, summary statistics, and missing values
- `02_data_cleaning_eda.ipynb`: cleaning report, KPI check, monthly revenue, and top product exploration
- `03_forecasting_model.ipynb`: monthly revenue forecasting, model comparison, and forecast visualization

## How To Run Locally

Install dependencies:

```bash
pip install -r requirements.txt
```

Run the Streamlit app:

```bash
streamlit run app.py
```

## Screenshots

Add screenshots here after running the app:

```text
screenshots/overview.png
screenshots/product-analysis.png
screenshots/forecasting.png
```

## Forecasting Method

The app aggregates sales into monthly revenue with two columns:

```text
month, revenue
```

For forecasting, the app creates time-based and lag features:

- `month_index`
- `month_number`
- `quarter`
- `lag_1`
- `lag_2`
- `rolling_mean_3`

If there is enough monthly data, the model uses `RandomForestRegressor`. If the dataset is too small for stable feature generation, the app falls back to a moving average forecast.

The forecasting tab compares several stable models:

- Moving Average
- Linear Regression
- RandomForestRegressor
- GradientBoostingRegressor

The app automatically selects the best model based on the lowest MAPE score.

When evaluation is possible, the app reports:

- MAE
- RMSE
- MAPE

## Future Improvements

- Add screenshot assets for portfolio presentation
- Add richer anomaly explanations
- Add PDF or HTML report export
- Add profit analysis only when the dataset includes a valid `Profit` column
