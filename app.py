import streamlit as st
import happybase
import pandas as pd
import pickle
import re
import warnings
from sklearn.exceptions import InconsistentVersionWarning

# --- Page Configuration ---
st.set_page_config(
    page_title="Twitter Sentiment Analysis",
    page_icon="🐦",
    layout="wide"
)

# --- HBase Connection ---
@st.cache_resource
def get_hbase_connection():
    """Establishes and caches the HBase connection."""
    try:
        # CORRECTED LINE: Increased the timeout from 5000ms to 30000ms (30 seconds)
        # This prevents the connection from being aborted on long-running scans.
        connection = happybase.Connection('localhost', 9090, timeout=30000)
        connection.tables() # Test connection
        return connection
    except Exception as e:
        st.error(f"Failed to connect to HBase: {e}")
        return None

connection = get_hbase_connection()

# --- Model Loading ---
@st.cache_resource
def load_models():
    """Loads and caches the ML models and vectorizer."""
    try:
        with warnings.catch_warnings():
            warnings.simplefilter("ignore", category=InconsistentVersionWarning)
            log_reg = pickle.load(open("models/logistic_regression_model.pkl", "rb"))
            nb_model = pickle.load(open("models/naive_bayes_model.pkl", "rb"))
            vectorizer = pickle.load(open("models/tfidf_vectorizer.pkl", "rb"))
        return log_reg, nb_model, vectorizer
    except FileNotFoundError:
        st.error("Model files not found. Make sure the 'models' directory is in the correct path.")
        return None, None, None

log_reg, nb_model, vectorizer = load_models()

# --- Text Cleaning Function (from twitter_pipeline.py) ---
def clean_tweet_text(tweet_text):
    """Clean tweet text for sentiment analysis"""
    tweet_text = re.sub(r'http[s]?://(?:[a-zA-Z]|[0-9]|[$-_@.&+]|[!*\\(\\),]|(?:%[0-9a-fA-F][0-9a-fA-F]))+', '', tweet_text)
    tweet_text = re.sub(r'@\w+', '', tweet_text)
    tweet_text = re.sub(r'#', '', tweet_text)
    tweet_text = re.sub(r'[^a-zA-Z\s]', '', tweet_text)
    tweet_text = tweet_text.lower()
    tweet_text = ' '.join(tweet_text.split())
    return tweet_text

# --- Data Loading from HBase ---
@st.cache_data(ttl=60) # Cache data for 60 seconds
def fetch_data_from_hbase(_conn):
    """Fetches data from HBase and returns a pandas DataFrame."""
    if _conn is None:
        return pd.DataFrame()
    try:
        table = _conn.table('twitter_sentiment')
        rows = []
        # Use 'reverse=True' to get the latest tweets first
        for key, data in table.scan(limit=1000, reverse=True):
            row_data = {
                'timestamp': data.get(b'meta:timestamp', b'').decode(),
                'original_tweet': data.get(b'text:original', b'').decode(),
                'sentiment_lr': int(data.get(b'analysis:sentiment_lr', b'0').decode()),
                'sentiment_nb': int(data.get(b'analysis:sentiment_nb', b'0').decode()),
            }
            rows.append(row_data)

        if not rows:
            return pd.DataFrame()

        df = pd.DataFrame(rows)
        df['timestamp'] = pd.to_datetime(df['timestamp'], unit='s')
        df = df.sort_values('timestamp', ascending=False).reset_index(drop=True)
        return df
    except Exception as e:
        st.error(f"Error fetching data from HBase: {e}")
        return pd.DataFrame()

# --- UI Layout ---
st.title("🐦 Real-Time Twitter Sentiment Analysis Dashboard")
st.markdown("This dashboard displays sentiment analysis results from tweets collected in real-time.")

# --- Main Dashboard Section ---
if connection:
    st.header("📊 Live Sentiment Dashboard")

    if st.button("🔄 Refresh Data"):
        st.cache_data.clear()

    df = fetch_data_from_hbase(connection)

    if not df.empty:
        total_tweets = len(df)
        # Using Logistic Regression for the main dashboard metrics
        positive_tweets = df[df['sentiment_lr'] == 1].shape[0]
        negative_tweets = df[df['sentiment_lr'] == 0].shape[0]
        positive_percentage = (positive_tweets / total_tweets) * 100 if total_tweets > 0 else 0

        col1, col2, col3 = st.columns(3)
        col1.metric("Total Tweets Analyzed", f"{total_tweets}")
        col2.metric("Positive Sentiment", f"{positive_percentage:.1f}%", f"{positive_tweets} tweets")
        col3.metric("Negative Sentiment", f"{100-positive_percentage:.1f}%", f"{negative_tweets} tweets")

        st.subheader("Sentiment Distribution (Logistic Regression)")
        sentiment_counts = df['sentiment_lr'].value_counts().rename({1: 'Positive', 0: 'Negative'})
        st.bar_chart(sentiment_counts)

        st.subheader("📜 Recent Tweets")
        # Displaying a cleaner version of the dataframe
        display_df = df[['timestamp', 'original_tweet', 'sentiment_lr']].copy()
        display_df['sentiment_lr'] = display_df['sentiment_lr'].map({1: 'Positive 😊', 0: 'Negative 😞'})
        display_df.rename(columns={'timestamp': 'Timestamp', 'original_tweet': 'Tweet', 'sentiment_lr': 'Sentiment (LR)'}, inplace=True)
        st.dataframe(display_df, use_container_width=True)
    else:
        st.warning("No data found in HBase. Make sure the `twitter_pipeline.py` script is running.")

# --- Manual Testing Section ---
st.header("🧪 Test a Tweet")
if all([log_reg, nb_model, vectorizer]):
    user_text = st.text_area("Enter text to analyze:", "I love using Streamlit and scikit-learn!")
    if st.button("Analyze Sentiment"):
        if user_text:
            clean_text = clean_tweet_text(user_text)
            features = vectorizer.transform([clean_text])
            
            pred_lr_val = log_reg.predict(features)[0]
            pred_nb_val = nb_model.predict(features)[0]

            pred_lr = "Positive 😊" if pred_lr_val == 1 else "Negative 😞"
            pred_nb = "Positive 😊" if pred_nb_val == 1 else "Negative 😞"

            col1, col2 = st.columns(2)
            col1.metric("Logistic Regression", pred_lr)
            col2.metric("Naive Bayes", pred_nb)
else:
    st.warning("Models are not loaded. Cannot perform live analysis.")

