
# stock_utils/visualization.py
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import pandas as pd

def create_stock_chart(df, predictions, symbol):
    """Create interactive stock chart"""
    if df.empty or 'Close' not in df.columns:
        return "<div>No chart data available</div>"
    
    try:
        # Create subplots
        fig = make_subplots(
            rows=2, cols=1,
            shared_xaxes=True,
            vertical_spacing=0.1,
            row_heights=[0.7, 0.3],
            subplot_titles=('Price Chart', 'RSI')
        )

        # Price Chart - Close Price
        fig.add_trace(go.Scatter(
            x=df.index, y=df['Close'],
            name='Close Price',
            line=dict(color='#3366cc', width=2),
            hovertemplate='Date: %{x|%b %d, %Y}<br>Close: %{y:.2f}<extra></extra>'
        ), row=1, col=1)

        # Moving Averages
        ma_colors = {'MA20': '#ff9900', 'MA50': '#109618', 'MA200': '#990099'}
        for ma, color in ma_colors.items():
            if ma in df.columns:
                fig.add_trace(go.Scatter(
                    x=df.index, y=df[ma],
                    name=ma,
                    line=dict(color=color, width=1.5),
                    hovertemplate=f'{ma}: %{{y:.2f}}<extra></extra>'
                ), row=1, col=1)

        # Predictions (if available)
        if predictions is not None and not predictions.empty:
            fig.add_trace(go.Scatter(
                x=predictions.index,
                y=predictions['Predicted'],
                name='Predicted',
                line=dict(color='#dc3912', width=2, dash='dot'),
                hovertemplate='Predicted: %{y:.2f}<extra></extra>'
            ), row=1, col=1)

        # RSI Chart
        if 'RSI' in df.columns:
            fig.add_trace(go.Scatter(
                x=df.index, y=df['RSI'],
                name='RSI',
                line=dict(color='#0099c6', width=1.5),
                hovertemplate='RSI: %{y:.1f}<extra></extra>'
            ), row=2, col=1)
            
            # Add RSI reference lines
            fig.add_hline(y=70, line_dash="dash", line_color="red", row=2, col=1)
            fig.add_hline(y=30, line_dash="dash", line_color="green", row=2, col=1)
            fig.add_hline(y=50, line_dash="dot", line_color="gray", row=2, col=1)

        # Update layout
        fig.update_layout(
            height=700,
            title=f'{symbol} Stock Analysis',
            hovermode='x unified',
            plot_bgcolor='white',
            showlegend=True,
            legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1)
        )
        
        # Update axes
        fig.update_yaxes(title_text="Price", row=1, col=1)
        fig.update_yaxes(title_text="RSI", range=[0, 100], row=2, col=1)
        fig.update_xaxes(title_text="Date", row=2, col=1)

        return fig.to_html(full_html=False, include_plotlyjs='cdn')
    
    except Exception as e:
        print(f"Chart creation error: {str(e)}")
        return f"<div>Error creating chart: {str(e)}</div>"