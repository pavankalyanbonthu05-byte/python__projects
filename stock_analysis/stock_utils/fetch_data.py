
# stock_utils/fetch_data.py
import yfinance as yf
from datetime import datetime, timedelta
import pandas as pd
import numpy as np

def fetch_stock_data(ticker, years=2):
    """Fetch stock data with 52-week high/low and current day data"""
    if not ticker or not isinstance(ticker, str):
        return pd.DataFrame(), {}
    
    end_date = datetime.now()
    start_date = end_date - timedelta(days=365 * years)
    
    try:
        print(f"Fetching data for {ticker}...")
        
        # Fetch historical data
        stock = yf.Ticker(ticker)
        
        # Try multiple periods to get data
        df = None
        for period in [f"{years}y", "2y", "1y", "6mo"]:
            try:
                df = stock.history(period=period)
                if not df.empty:
                    print(f"Successfully fetched {period} data for {ticker}")
                    break
            except:
                continue
        
        if df is None or df.empty:
            print(f"No historical data found for {ticker}")
            return pd.DataFrame(), {}
        
        if 'Close' not in df.columns:
            print(f"No Close column in data for {ticker}")
            return pd.DataFrame(), {}
        
        # Calculate 52-week high/low
        df['52w_high'] = df['High'].rolling(window=252, min_periods=1).max()
        df['52w_low'] = df['Low'].rolling(window=252, min_periods=1).min()
        
        # Get today's data
        today_stats = {}
        current_date = datetime.now().strftime('%Y-%m-%d')
        
        try:
            today_data = stock.history(period="1d")
            if not today_data.empty:
                close_price = float(today_data['Close'].iloc[-1])
                open_price = float(today_data['Open'].iloc[-1])
                change = close_price - open_price
                change_percent = (change / open_price) * 100 if open_price != 0 else 0
                
                today_stats = {
                    'Date': current_date,
                    'Open': open_price,
                    'High': float(today_data['High'].iloc[-1]),
                    'Low': float(today_data['Low'].iloc[-1]),
                    'Close': close_price,
                    'Change': change,
                    'ChangePercent': change_percent,
                    '52w_high': float(df['52w_high'].iloc[-1]),
                    '52w_low': float(df['52w_low'].iloc[-1])
                }
                print(f"Today's data found for {ticker}")
            else:
                # Use last available data
                close_price = float(df['Close'].iloc[-1])
                open_price = float(df['Open'].iloc[-1])
                change = close_price - open_price
                change_percent = (change / open_price) * 100 if open_price != 0 else 0
                
                today_stats = {
                    'Date': current_date,
                    'Open': open_price,
                    'High': float(df['High'].iloc[-1]),
                    'Low': float(df['Low'].iloc[-1]),
                    'Close': close_price,
                    'Change': change,
                    'ChangePercent': change_percent,
                    '52w_high': float(df['52w_high'].iloc[-1]),
                    '52w_low': float(df['52w_low'].iloc[-1])
                }
                print(f"Using last available data for {ticker}")
        except Exception as e:
            print(f"Error getting today's data for {ticker}: {e}")
            # Use last available data as fallback
            close_price = float(df['Close'].iloc[-1])
            open_price = float(df['Open'].iloc[-1])
            change = close_price - open_price
            change_percent = (change / open_price) * 100 if open_price != 0 else 0
            
            today_stats = {
                'Date': current_date,
                'Open': open_price,
                'High': float(df['High'].iloc[-1]),
                'Low': float(df['Low'].iloc[-1]),
                'Close': close_price,
                'Change': change,
                'ChangePercent': change_percent,
                '52w_high': float(df['52w_high'].iloc[-1]),
                '52w_low': float(df['52w_low'].iloc[-1])
            }
        
        # Calculate moving averages
        for window in [20, 50, 200]:
            df[f'MA{window}'] = df['Close'].rolling(window=window).mean()
        
        # Calculate RSI
        try:
            delta = df['Close'].diff()
            gain = (delta.where(delta > 0, 0)).fillna(0)
            loss = (-delta.where(delta < 0, 0)).fillna(0)
            
            avg_gain = gain.rolling(window=14).mean()
            avg_loss = loss.rolling(window=14).mean()
            
            # Handle division by zero
            rs = avg_gain / avg_loss.replace(0, 0.0001)
            df['RSI'] = 100 - (100 / (1 + rs))
        except Exception as e:
            print(f"Error calculating RSI for {ticker}: {e}")
            df['RSI'] = 50  # Default value
        
        # Fill NaN values
        df = df.fillna(method='ffill').fillna(method='bfill')
        
        print(f"Successfully processed data for {ticker}")
        return df, today_stats
    
    except Exception as e:
        print(f"Error fetching {ticker}: {str(e)}")
        return pd.DataFrame(), {}