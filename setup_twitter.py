"""
Twitter API Setup Helper
Run this script to get instructions for setting up Twitter API credentials
"""

def print_setup_instructions():
    print("=" * 60)
    print("🐦 TWITTER API SETUP INSTRUCTIONS")
    print("=" * 60)
    print()

    print("1. Go to: https://developer.twitter.com/en/portal/dashboard")
    print("2. Sign in with your Twitter account")
    print("3. Create a new App or use existing one")
    print("4. Get your API credentials from the App settings")
    print()

    print("📋 REQUIRED CREDENTIALS:")
    print("- API Key (Consumer Key)")
    print("- API Secret (Consumer Secret)")
    print("- Access Token")
    print("- Access Token Secret")
    print("- Bearer Token")
    print()

    print("📝 UPDATE config.py WITH YOUR CREDENTIALS:")
    print("Open config.py and replace the placeholder values:")
    print()
    print("TWITTER_API_KEY = 'your_actual_api_key'")
    print("TWITTER_API_SECRET = 'your_actual_api_secret'")
    print("TWITTER_ACCESS_TOKEN = 'your_actual_access_token'")
    print("TWITTER_ACCESS_TOKEN_SECRET = 'your_actual_access_token_secret'")
    print("TWITTER_BEARER_TOKEN = 'your_actual_bearer_token'")
    print()

    print("🎯 CUSTOMIZE YOUR SEARCH:")
    print("You can modify SEARCH_KEYWORDS in config.py to track different topics:")
    print("SEARCH_KEYWORDS = ['AI', 'artificial intelligence', 'chatgpt', 'openai']")
    print()

    print("🚀 READY TO RUN:")
    print("1. Update config.py with your credentials")
    print("2. Run: python twitter_pipeline.py")
    print("3. Watch real-time sentiment analysis!")
    print()

    print("=" * 60)

if __name__ == "__main__":
    print_setup_instructions()
