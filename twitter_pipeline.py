import happybase
import pickle
import time
import uuid
import tweepy
from config import *
import warnings
from sklearn.exceptions import InconsistentVersionWarning

# ✅ Setup Twitter API client
def setup_twitter_client():
    """Initialize Twitter API client"""
    client = tweepy.Client(
        bearer_token=TWITTER_BEARER_TOKEN,
        consumer_key=TWITTER_API_KEY,
        consumer_secret=TWITTER_API_SECRET,
        access_token=TWITTER_ACCESS_TOKEN,
        access_token_secret=TWITTER_ACCESS_TOKEN_SECRET,
        wait_on_rate_limit=True  # 👈 Automatically waits when rate limit is hit
    )
    return client

# ✅ Clean tweet text
def clean_tweet_text(tweet_text):
    """Clean tweet text for sentiment analysis"""
    import re

    # Remove URLs
    tweet_text = re.sub(r'http[s]?://(?:[a-zA-Z]|[0-9]|[$-_@.&+]|[!*\\(\\),]|(?:%[0-9a-fA-F][0-9a-fA-F]))+', '', tweet_text)

    # Remove mentions
    tweet_text = re.sub(r'@\w+', '', tweet_text)

    # Remove hashtags (keep the text)
    tweet_text = re.sub(r'#', '', tweet_text)

    # Remove special characters and digits
    tweet_text = re.sub(r'[^a-zA-Z\s]', '', tweet_text)

    # Convert to lowercase
    tweet_text = tweet_text.lower()

    # Remove extra whitespace
    tweet_text = ' '.join(tweet_text.split())

    return tweet_text

# ✅ Stream real-time tweets with rate limit handling
def stream_tweets(client):
    """Stream real-time tweets from Twitter API with proper rate limiting"""

    # Create a query from keywords
    query = ' OR '.join(SEARCH_KEYWORDS)

    retry_delay = 60  # Start with 60 seconds delay

    while True:
        try:
            # Search for recent tweets
            tweets = client.search_recent_tweets(
                query=query,
                max_results=TWEET_COUNT,
                tweet_fields=['created_at', 'text', 'author_id', 'lang']
            )

            if tweets.data:
                for tweet in tweets.data:
                    if tweet.lang == LANGUAGE:  # Filter by language
                        yield tweet.text
                        time.sleep(1)  # Small delay between yields to avoid flooding
                # Reset retry delay on success
                retry_delay = 60
            else:
                print("No new tweets found. Waiting before retry...")
                time.sleep(retry_delay)

        except tweepy.TooManyRequests as e:
            # Handle Twitter rate limit (429 Too Many Requests)
            reset_time = int(e.response.headers.get("x-rate-limit-reset", time.time() + 900))
            wait_time = max(reset_time - int(time.time()), 60)  # At least 60 seconds
            print(f"🚦 Rate limit reached. Waiting {wait_time} seconds before retry...")
            time.sleep(wait_time)
            # Exponential backoff
            retry_delay = min(retry_delay * 2, 600)  # Cap at 10 minutes

        except Exception as e:
            print(f"❌ Error fetching tweets: {e}")
            print(f"Waiting {retry_delay} seconds before retry...")
            time.sleep(retry_delay)
            # Exponential backoff
            retry_delay = min(retry_delay * 2, 600)

# ✅ Process and store tweets
def main():
    """Main function to process real-time tweets"""
    # ✅ Connect to HBase
    print("🔌 Connecting to HBase...")
    connection = happybase.Connection('localhost', 9090)
    table = connection.table('twitter_sentiment')
    print("   ✅ Connected to HBase table 'twitter_sentiment'")

    # ✅ Load models and vectorizer
    print("🧠 Loading ML models...")
    # Suppress InconsistentVersionWarning while loading models
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", category=InconsistentVersionWarning)
        log_reg = pickle.load(open("models/logistic_regression_model.pkl", "rb"))
        nb_model = pickle.load(open("models/naive_bayes_model.pkl", "rb"))
        vectorizer = pickle.load(open("models/tfidf_vectorizer.pkl", "rb"))
    print("   ✅ Models loaded successfully")



    print("🐦 Initializing Twitter client...")
    print("🚀 Starting real-time Twitter sentiment analysis...")
    print(f"📡 Tracking keywords: {', '.join(SEARCH_KEYWORDS)}")

    client = setup_twitter_client()
    tweet_count = 0

    while True:
        tweet_batch = list(stream_tweets(client))  # Collect tweets in a batch
        if tweet_batch:
            for tweet in tweet_batch:
                try:
                    # Clean the tweet text
                    clean_text = clean_tweet_text(tweet)

                    # Skip if text is too short
                    if len(clean_text) < 10:
                        continue

                    # Vectorize
                    features = vectorizer.transform([clean_text])

                    # Predictions
                    sentiment_lr = log_reg.predict(features)[0]
                    sentiment_nb = nb_model.predict(features)[0]

                    # Generate unique row key
                    row_key = str(uuid.uuid4())

                    # Insert into HBase
                    table.put(row_key, {
                        b'meta:timestamp': str(time.time()).encode(),
                        b'text:original': tweet.encode(),
                        b'text:clean': clean_text.encode(),
                        b'analysis:sentiment_lr': str(sentiment_lr).encode(),
                        b'analysis:sentiment_nb': str(sentiment_nb).encode()
                    })

                    tweet_count += 1
                    print(f"✅ [{tweet_count}] Stored: {tweet[:50]}... → LR:{sentiment_lr}, NB:{sentiment_nb}")

                    # Optional: tiny delay to avoid overwhelming DB
                    time.sleep(0.2)

                except Exception as e:
                    print(f"❌ Error processing tweet: {e}")
                    continue
        else:
            print("No tweets fetched in this batch. Waiting before next attempt...")

        # Wait before next API call to avoid rate limits
        print("Waiting 120 seconds before next batch...")
        time.sleep(120)  # Wait 2 minutes between batches

if __name__ == "__main__":
    main()
