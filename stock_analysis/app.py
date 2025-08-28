
# app.py
from flask import Flask, render_template, request, jsonify
from stock_utils.fetch_data import fetch_stock_data
from stock_utils.predict import predict_future_prices
from stock_utils.visualization import create_stock_chart
import sys
import os
import yfinance as yf

# Add current directory to path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

app = Flask(__name__)

# Comprehensive list of global stock symbols including Indian stocks
GLOBAL_STOCKS = [
    # US Stocks
    'AAPL', 'MSFT', 'GOOGL', 'AMZN', 'META', 'TSLA', 'NVDA', 'JPM', 'JNJ', 'V',
    'PG', 'UNH', 'HD', 'DIS', 'BAC', 'MA', 'CMCSA', 'ADBE', 'NFLX', 'PYPL',
    'INTC', 'CRM', 'PEP', 'CSCO', 'TMO', 'ABT', 'AVGO', 'COST', 'ACN', 'QCOM',
    'DHR', 'MDT', 'TXN', 'NKE', 'LIN', 'HON', 'PM', 'UNP', 'LOW', 'UPS',
    'IBM', 'SBUX', 'RTX', 'INTU', 'AMGN', 'CAT', 'GS', 'BA', 'MMM', 'GE',
    'WMT', 'XOM', 'CVX', 'PFE', 'MRK', 'ABBV', 'T', 'VZ', 'KO', 'WFC',
    
    # ETFs
    'SPY', 'QQQ', 'VTI', 'IVV', 'VOO', 'DIA', 'IWM', 'GLD', 'SLV', 'USO',
    'ARKK', 'TLT', 'HYG', 'LQD', 'EFA', 'EEM', 'IEMG', 'VEU', 'VWO', 'BND',
    
    # Indian Stocks (NSE symbols with .NS suffix for Yahoo Finance)
    'RELIANCE.NS', 'TCS.NS', 'HDFCBANK.NS', 'INFY.NS', 'ICICIBANK.NS',
    'HINDUNILVR.NS', 'SBIN.NS', 'BHARTIARTL.NS', 'ITC.NS', 'KOTAKBANK.NS',
    'BAJFINANCE.NS', 'LT.NS', 'HCLTECH.NS', 'AXISBANK.NS', 'MARUTI.NS',
    'ASIANPAINT.NS', 'TITAN.NS', 'M&M.NS', 'SUNPHARMA.NS', 'BAJAJFINSV.NS',
    'WIPRO.NS', 'ONGC.NS', 'POWERGRID.NS', 'NTPC.NS', 'INDUSINDBK.NS',
    'ULTRACEMCO.NS', 'TECHM.NS', 'ADANIPORTS.NS', 'JSWSTEEL.NS', 'TATASTEEL.NS',
    'HINDALCO.NS', 'GRASIM.NS', 'DRREDDY.NS', 'CIPLA.NS', 'DIVISLAB.NS',
    'BRITANNIA.NS', 'HDFCLIFE.NS', 'SBILIFE.NS', 'UPL.NS', 'TATAMOTORS.NS',
    'NESTLEIND.NS', 'BPCL.NS', 'HEROMOTOCO.NS', 'COALINDIA.NS', 'EICHERMOT.NS',
    'ADANIENT.NS', 'SHREECEM.NS', 'HINDPETRO.NS', 'IOC.NS', 'VEDL.NS',
    
    # Indian Stocks without .NS (for display)
    'RELIANCE', 'TCS', 'HDFCBANK', 'INFY', 'ICICIBANK',
    'HINDUNILVR', 'SBIN', 'BHARTIARTL', 'ITC', 'KOTAKBANK',
    'BAJFINANCE', 'LT', 'HCLTECH', 'AXISBANK', 'MARUTI',
    'ASIANPAINT', 'TITAN', 'M&M', 'SUNPHARMA', 'BAJAJFINSV',
    'WIPRO', 'ONGC', 'POWERGRID', 'NTPC', 'INDUSINDBK',
    'ULTRACEMCO', 'TECHM', 'ADANIPORTS', 'JSWSTEEL', 'TATASTEEL',
    'HINDALCO', 'GRASIM', 'DRREDDY', 'CIPLA', 'DIVISLAB',
    'BRITANNIA', 'HDFCLIFE', 'SBILIFE', 'UPL', 'TATAMOTORS',
    'NESTLEIND', 'BPCL', 'HEROMOTOCO', 'COALINDIA', 'EICHERMOT',
    'ADANIENT', 'SHREECEM', 'HINDPETRO', 'IOC', 'VEDL',
    
    # Other International
    'TSM', 'ASML', 'SONY', 'SNE', 'TM', 'RY', 'TD', 'BNS', 'BMO', 'SHOP',
    'SQ', 'SE', 'PDD', 'BABA', 'JD', 'TCEHY', 'NTES', 'BIDU', 'MBLY', 'LI',
    'NIO', 'XPEV', 'SNOW', 'DASH', 'UBER', 'LYFT', 'ABNB', 'ZM', 'DOCU', 'CRWD',
    
    # Cryptocurrencies
    'BTC-USD', 'ETH-USD', 'BNB-USD', 'ADA-USD', 'XRP-USD', 'DOGE-USD', 'DOT-USD',
    'SOL-USD', 'MATIC-USD', 'LTC-USD', 'BCH-USD', 'LINK-USD', 'UNI-USD', 'AVAX-USD',
    
    # Forex
    'EURUSD=X', 'GBPUSD=X', 'USDJPY=X', 'USDCHF=X', 'AUDUSD=X', 'USDCAD=X', 'NZDUSD=X',
    
    # Commodities
    'GC=F', 'SI=F', 'CL=F', 'NG=F', 'HG=F', 'ZC=F', 'ZS=F', 'ZW=F', 'KE=F'
]

@app.route('/', methods=['GET', 'POST'])
def index():
    default_symbol = 'AAPL'
    
    if request.method == 'POST':
        symbol = request.form.get('symbol', default_symbol).upper().strip()
        days = int(request.form.get('days', 30))
        
        if not symbol:
            symbol = default_symbol
            
        print(f"Processing request for symbol: {symbol}")
            
        try:
            # Fetch stock data
            df, today_stats = fetch_stock_data(symbol)
            
            if df.empty or not today_stats:
                error_msg = f"No data found for {symbol}. Please check the symbol and try again."
                print(error_msg)
                return render_template("index.html", 
                                    error=error_msg,
                                    default_symbol=default_symbol)
            
            # Generate predictions
            predictions = predict_future_prices(df, days)
            
            # Create chart
            chart_html = create_stock_chart(df, predictions, symbol)
            
            # Get final prediction value safely
            final_prediction = None
            if predictions is not None and not predictions.empty:
                final_prediction = predictions.iloc[-1]['Predicted']
            
            print(f"Successfully generated analysis for {symbol}")
            return render_template("index.html",
                                ticker=symbol,
                                today_stats=today_stats,
                                chart_html=chart_html,
                                prediction=final_prediction,
                                days=days,
                                default_symbol=default_symbol)
        
        except Exception as e:
            error_msg = f"Error processing {symbol}: {str(e)}"
            print(error_msg)
            return render_template("index.html", 
                                error=error_msg,
                                default_symbol=default_symbol)
    
    # GET request - show empty form
    return render_template("index.html", default_symbol=default_symbol)

@app.route('/search_stocks')
def search_stocks():
    query = request.args.get('q', '').upper()
    if not query:
        return jsonify([])
    
    # Filter stocks that start with or contain the query
    results = []
    
    # First priority: stocks that start with the query
    starts_with = [stock for stock in GLOBAL_STOCKS if stock.startswith(query)]
    results.extend(starts_with)
    
    # Second priority: stocks that contain the query (but don't start with it)
    contains = [stock for stock in GLOBAL_STOCKS if query in stock and stock not in starts_with]
    results.extend(contains)
    
    # Remove duplicates and limit to 15 results
    unique_results = []
    seen = set()
    for stock in results:
        if stock not in seen:
            unique_results.append(stock)
            seen.add(stock)
    
    return jsonify(unique_results[:15])

if __name__ == '__main__':
    print("Starting Flask application...")
    print(f"Loaded {len(GLOBAL_STOCKS)} stock symbols for auto-complete")
    app.run(debug=True, host='0.0.0.0', port=5000)