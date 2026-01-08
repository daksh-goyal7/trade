import streamlit as st
import yfinance as yf
import pandas as pd
from ta.momentum import RSIIndicator
from newsapi import NewsApiClient
import time

# API Keys (get free from newsapi.org)
NEWS_API_KEY = '9d90f944f0a641f2ae7be99407bdfde5'  # Replace with your key

# Function to get fundamentals
def get_fundamentals(ticker):
    stock = yf.Ticker(ticker)
    info = stock.info
    earnings_growth = info.get('earningsGrowth', 0)
    profit_margin = info.get('profitMargins', 0)
    score = 0
    if earnings_growth > 0.1: score += 1  # Future growth proxy
    if profit_margin > 0.05: score += 1  # Profit/loss proxy
    return score

# Function to get sentiment from news
def get_sentiment(ticker):
    newsapi = NewsApiClient(api_key=NEWS_API_KEY)
    articles = newsapi.get_everything(q=ticker, language='en', sort_by='relevancy', page_size=10)
    positive_words = ['growth', 'profit', 'strong', 'rise']
    negative_words = ['loss', 'decline', 'weak', 'fall']
    pos_count = sum(1 for article in articles['articles'] for word in positive_words if word in article['title'].lower())
    neg_count = sum(1 for article in articles['articles'] for word in negative_words if word in article['title'].lower())
    return pos_count - neg_count  # Positive if >0 (company image proxy)

# Main app
st.title("Intraday Trading Advisor (India) - 2:1 P/L Ratio")

ticker = st.selectbox("Select Stock", ["RELIANCE.NS", "TCS.NS", "INFY.NS"])  # Add more NSE tickers

if st.button("Start Monitoring"):
    placeholder = st.empty()
    while True:
        # Fetch data
        data = yf.download(ticker, period='1d', interval='1m')
        if data.empty:
            st.error("No data available.")
            break
        
        # Calculate RSI
        rsi = RSIIndicator(data['Close']).rsi()
        current_rsi = rsi.iloc[-1]
        
        # Fundamentals and sentiment
        fund_score = get_fundamentals(ticker)
        sent_score = get_sentiment(ticker.split('.')[0])  # Remove .NS for news
        
        # Signal logic
        current_price = data['Close'].iloc[-1]
        buy_signal = current_rsi < 30 and fund_score >= 1 and sent_score > 0
        sell_signal = current_rsi > 70 or (current_price < current_price * 0.99)  # 1% stop-loss
        
        # Display
        with placeholder.container():
            st.write(f"Current Price: {current_price:.2f}")
            st.write(f"RSI: {current_rsi:.2f}")
            st.write(f"Fundamental Score: {fund_score}/2 (Earnings Growth, Profit Margin)")
            st.write(f"Sentiment Score: {sent_score} (News Positivity)")
            if buy_signal:
                st.success(f"BUY SIGNAL: Target +2% ({current_price * 1.02:.2f}), Stop -1% ({current_price * 0.99:.2f})")
            elif sell_signal:
                st.warning("SELL SIGNAL: Exit trade.")
            else:
                st.info("HOLD: No clear signal.")
        
        time.sleep(60)  # Update every minute
