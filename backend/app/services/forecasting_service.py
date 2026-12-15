
from datetime import timedelta
from typing import List, Dict, Optional
import pandas as pd
import numpy as np
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_absolute_error, mean_squared_error

def _prepare_series(sales_rows: List[Dict]) -> pd.DataFrame:
    df = pd.DataFrame(sales_rows)
    if df.empty:
        return df
    df["date"] = pd.to_datetime(df["date"])
    df = df.sort_values("date")
    daily = df.groupby("date", as_index=False)["quantity_sold"].sum()
    # fill missing dates
    full_range = pd.date_range(daily["date"].min(), daily["date"].max(), freq="D")
    daily = daily.set_index("date").reindex(full_range, fill_value=0).rename_axis("date").reset_index()
    return daily

def moving_average_forecast(sales_rows: List[Dict], days_ahead: int = 7, window: int = 7) -> Dict:
    daily = _prepare_series(sales_rows)
    if daily.empty:
        return {"history": [], "forecast": [], "metrics": {}, "model": "moving_average"}
    daily["ma"] = daily["quantity_sold"].rolling(window=window, min_periods=1).mean()
    last_ma = float(daily["ma"].iloc[-1])
    last_date = daily["date"].iloc[-1]
    forecast = []
    for i in range(1, days_ahead + 1):
        d = (last_date + timedelta(days=i)).date().isoformat()
        forecast.append({"date": d, "predicted_quantity": round(last_ma, 2)})

    # simple backtest: predict each day by previous window mean
    actual = daily["quantity_sold"].values
    preds = daily["quantity_sold"].shift(1).rolling(window=window, min_periods=1).mean().fillna(method="bfill").values
    mae = float(mean_absolute_error(actual, preds)) if len(actual) > 1 else 0.0
    rmse = float(np.sqrt(mean_squared_error(actual, preds))) if len(actual) > 1 else 0.0

    history = [{"date": d.date().isoformat(), "quantity_sold": int(q), "moving_average": round(float(m),2)}
               for d, q, m in zip(daily["date"], daily["quantity_sold"], daily["ma"])]
    return {
        "history": history,
        "forecast": forecast,
        "metrics": {"mae": round(mae, 3), "rmse": round(rmse, 3), "window": window},
        "model": "moving_average",
        "avg_daily": round(last_ma, 2)
    }

def linear_regression_forecast(sales_rows: List[Dict], days_ahead: int = 7) -> Dict:
    daily = _prepare_series(sales_rows)
    if len(daily) < 3:
        return moving_average_forecast(sales_rows, days_ahead)
    daily["t"] = np.arange(len(daily))
    X = daily[["t"]].values
    y = daily["quantity_sold"].values
    model = LinearRegression()
    model.fit(X, y)
    preds_hist = model.predict(X)
    mae = float(mean_absolute_error(y, preds_hist))
    rmse = float(np.sqrt(mean_squared_error(y, preds_hist)))
    last_t = int(daily["t"].iloc[-1])
    last_date = daily["date"].iloc[-1]
    forecast = []
    for i in range(1, days_ahead + 1):
        d = (last_date + timedelta(days=i)).date().isoformat()
        pred = float(model.predict([[last_t + i]])[0])
        forecast.append({"date": d, "predicted_quantity": round(max(0, pred), 2)})
    history = [{"date": d.date().isoformat(), "quantity_sold": int(q)}
               for d, q in zip(daily["date"], daily["quantity_sold"])]
    return {
        "history": history,
        "forecast": forecast,
        "metrics": {"mae": round(mae, 3), "rmse": round(rmse, 3)},
        "model": "linear_regression",
        "avg_daily": round(float(np.mean(y)), 2)
    }

def recommend_restock(current_stock: int, forecast: List[Dict], days_ahead: int = 7) -> Dict:
    demand = sum(float(f["predicted_quantity"]) for f in forecast[:days_ahead])
    needed = max(0, int(np.ceil(demand - current_stock)))
    return {
        "current_stock": current_stock,
        "demand_forecast": round(demand, 2),
        "days_ahead": days_ahead,
        "recommended_order": needed,
        "status": "à commander" if needed > 0 else "stock suffisant"
    }
