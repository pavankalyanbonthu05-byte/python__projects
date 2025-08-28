
# stock_utils/predict.py
import numpy as np
import pandas as pd
from sklearn.preprocessing import MinMaxScaler

def predict_future_prices(df, days=30):
    """Generate future price predictions"""
    try:
        if df.empty or 'Close' not in df.columns:
            return None
        
        # Use the last available close price
        last_price = df['Close'].iloc[-1]
        
        # Simple prediction: random walk with slight upward bias
        predictions = []
        current_price = last_price
        
        for _ in range(days):
            # Small random change (±2%)
            change = np.random.normal(0.001, 0.01)
            current_price = current_price * (1 + change)
            predictions.append(current_price)
        
        # Create date range
        last_date = df.index[-1]
        future_dates = pd.date_range(
            start=last_date + pd.Timedelta(days=1),
            periods=days
        )
        
        return pd.DataFrame({
            'Predicted': predictions
        }, index=future_dates)
    
    except Exception as e:
        print(f"Prediction error: {str(e)}")
        return None