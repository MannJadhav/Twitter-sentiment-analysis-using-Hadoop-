"""
Complete System Testing Suite for Twitter Sentiment Analysis
Run this to test all components of the system
"""

import happybase
import pickle
import tweepy
from config import *
import time
import sys

def test_hbase_connection():
    """Test HBase connection and table operations"""
    print("🧪 Testing HBase Connection...")

    try:
        connection = happybase.Connection('localhost', 9090)
        table = connection.table('twitter_sentiment')

        # Test table access
        tables = connection.tables()
        print(f"   ✅ Available tables: {[t.decode() for t in tables]}")

        # Test write operation
        test_key = 'test_key_123'
        table.put(test_key, {
            b'meta:timestamp': str(time.time()).encode(),
            b'text:original': b'Test tweet for system validation',
            b'text:clean': b'test tweet for system validation',
            b'analysis:sentiment_lr': b'1',
            b'analysis:sentiment_nb': b'1'
        })
        print("   ✅ Write operation successful")

        # Test read operation
        row = table.row(test_key)
        print(f"   ✅ Read operation successful: {len(row)} columns")

        # Clean up test data
        table.delete(test_key)
        print("   ✅ Cleanup completed")

        connection.close()
        return True

    except Exception as e:
        print(f"   ❌ HBase test failed: {e}")
        return False

def test_models():
    """Test sentiment analysis models"""
    print("🧪 Testing ML Models...")

    try:
        # Load models
        log_reg = pickle.load(open("models/logistic_regression_model.pkl", "rb"))
        nb_model = pickle.load(open("models/naive_bayes_model.pkl", "rb"))
        vectorizer = pickle.load(open("models/tfidf_vectorizer.pkl", "rb"))

        # Test data
        test_tweets = [
            "I love this amazing AI tool!",
            "This is terrible and doesn't work",
            "It's okay, nothing special"
        ]

        for tweet in test_tweets:
            # Clean and vectorize
            clean_text = tweet.lower()
            features = vectorizer.transform([clean_text])

            # Get predictions
            sentiment_lr = log_reg.predict(features)[0]
            sentiment_nb = nb_model.predict(features)[0]

            print(f"   ✅ '{tweet[:30]}...' → LR:{sentiment_lr}, NB:{sentiment_nb}")

        return True

    except Exception as e:
        print(f"   ❌ Model test failed: {e}")
        return False

def test_twitter_api():
    """Test Twitter API connection"""
    print("🧪 Testing Twitter API Connection...")

    try:
        client = tweepy.Client(bearer_token=TWITTER_BEARER_TOKEN)

        # Test API call
        tweets = client.search_recent_tweets(
            query="AI",
            max_results=5,
            tweet_fields=['text', 'lang']
        )

        if tweets.data:
            print(f"   ✅ API connected! Found {len(tweets.data)} tweets")
            for tweet in tweets.data[:2]:  # Show first 2
                print(f"      📄 '{tweet.text[:50]}...'")
            return True
        else:
            print("   ⚠️  API connected but no tweets found")
            return True

    except Exception as e:
        print(f"   ❌ Twitter API test failed: {e}")
        return False

def test_complete_pipeline():
    """Test the complete pipeline with real data"""
    print("🧪 Testing Complete Pipeline...")

    try:
        # Import and run a single iteration
        import happybase
        import pickle
        import uuid
        import re

        # Setup
        connection = happybase.Connection('localhost', 9090)
        table = connection.table('twitter_sentiment')

        log_reg = pickle.load(open("models/logistic_regression_model.pkl", "rb"))
        nb_model = pickle.load(open("models/naive_bayes_model.pkl", "rb"))
        vectorizer = pickle.load(open("models/tfidf_vectorizer.pkl", "rb"))

        # Test with sample data
        test_tweet = "I love this amazing AI technology!"

        # Clean text
        clean_text = re.sub(r'http[s]?://(?:[a-zA-Z]|[0-9]|[$-_@.&+]|[!*\\(\\),]|(?:%[0-9a-fA-F][0-9a-fA-F]))+', '', test_tweet)
        clean_text = re.sub(r'@\w+', '', clean_text)
        clean_text = re.sub(r'#', '', clean_text)
        clean_text = re.sub(r'[^a-zA-Z\s]', '', clean_text)
        clean_text = clean_text.lower()
        clean_text = ' '.join(clean_text.split())

        # Vectorize and predict
        features = vectorizer.transform([clean_text])
        sentiment_lr = log_reg.predict(features)[0]
        sentiment_nb = nb_model.predict(features)[0]

        # Store in HBase
        row_key = str(uuid.uuid4())
        table.put(row_key, {
            b'meta:timestamp': str(time.time()).encode(),
            b'text:original': test_tweet.encode(),
            b'text:clean': clean_text.encode(),
            b'analysis:sentiment_lr': str(sentiment_lr).encode(),
            b'analysis:sentiment_nb': str(sentiment_nb).encode()
        })

        print(f"   ✅ Pipeline test successful: '{test_tweet}' → LR:{sentiment_lr}, NB:{sentiment_nb}")

        # Verify storage
        row = table.row(row_key)
        if row:
            print(f"   ✅ Data stored successfully: {len(row)} columns")

        # Cleanup
        table.delete(row_key)
        connection.close()

        return True

    except Exception as e:
        print(f"   ❌ Pipeline test failed: {e}")
        return False

def run_all_tests():
    """Run all system tests"""
    print("=" * 60)
    print("🐦 TWITTER SENTIMENT ANALYSIS - COMPLETE SYSTEM TEST")
    print("=" * 60)
    print()

    tests = [
        ("HBase Connection", test_hbase_connection),
        ("ML Models", test_models),
        ("Twitter API", test_twitter_api),
        ("Complete Pipeline", test_complete_pipeline)
    ]

    results = []

    for test_name, test_func in tests:
        print(f"🔍 {test_name}")
        result = test_func()
        results.append((test_name, result))
        print()

    # Summary
    print("=" * 60)
    print("📊 TEST RESULTS SUMMARY")
    print("=" * 60)

    passed = 0
    for test_name, result in results:
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"{test_name:<20} {status}")
        if result:
            passed += 1

    print()
    print(f"Overall: {passed}/{len(results)} tests passed")

    if passed == len(results):
        print("🎉 ALL TESTS PASSED! System is ready for production.")
        return True
    else:
        print("⚠️  Some tests failed. Check the errors above.")
        return False

if __name__ == "__main__":
    success = run_all_tests()
    sys.exit(0 if success else 1)
