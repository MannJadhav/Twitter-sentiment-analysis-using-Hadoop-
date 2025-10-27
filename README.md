# 🐦 Real-Time Twitter Sentiment Analysis with HBase

A comprehensive system for real-time sentiment analysis of Twitter (X) data using machine learning models and HBase for storage.

## 🚀 Features

- **Real-time Twitter API integration** using Tweepy
- **Dual sentiment analysis** with Logistic Regression and Naive Bayes
- **HBase storage** for scalable data persistence
- **Text preprocessing** and cleaning pipeline
- **Configurable keyword tracking**
- **Error handling and retry logic**

## 📋 Prerequisites

- Python 3.8+
- Docker and Docker Compose
- Twitter Developer Account with API access

## 🛠️ Installation & Setup

### 1. Clone and Setup Environment
```bash
cd "C:/Users/Dell/Desktop/BDA Mini project"
python -m venv venv
venv\\Scripts\\activate  # On Windows
pip install -r requirements.txt
```

### 2. Start HBase Infrastructure
```bash
docker-compose up -d
```

### 3. Setup HBase Table
```bash
python setup_hbase.py
```

### 4. Configure Twitter API
```bash
python setup_twitter.py
```

Follow the instructions to get your Twitter API credentials from https://developer.twitter.com/en/portal/dashboard

### 5. Update Configuration
Edit `config.py` with your Twitter API credentials:
```python
TWITTER_API_KEY = "your_api_key_here"
TWITTER_API_SECRET = "your_api_secret_here"
TWITTER_ACCESS_TOKEN = "your_access_token_here"
TWITTER_ACCESS_TOKEN_SECRET = "your_access_token_secret_here"
TWITTER_BEARER_TOKEN = "your_bearer_token_here"

# Customize keywords to track
SEARCH_KEYWORDS = ["AI", "artificial intelligence", "machine learning", "chatgpt"]
```

## 🎯 Usage

### Start Real-Time Analysis
```bash
python twitter_pipeline.py
```

### Expected Output
```
🚀 Starting real-time Twitter sentiment analysis...
📡 Tracking keywords: AI, artificial intelligence, machine learning, chatgpt
💾 Storing results in HBase...
✅ [1] Stored: Just tried ChatGPT for the first time - amazing!... → LR:1, NB:1
✅ [2] Stored: AI is taking over jobs, this is concerning... → LR:0, NB:0
✅ [3] Stored: Machine learning models are getting so advanced... → LR:1, NB:1
```

## 📊 Understanding Results

- **LR:1, NB:1** = Positive sentiment (both models agree)
- **LR:0, NB:0** = Negative sentiment (both models agree)
- **LR:1, NB:0** = Mixed/conflicting sentiment

## 🏗️ System Architecture

```
Twitter API → Tweepy → Text Cleaning → ML Models → HBase Storage
                     ↓
                Sentiment Analysis
                     ↓
                 Real-time Processing
```

## 📁 Project Structure

```
├── config.py              # Twitter API configuration
├── twitter_pipeline.py            # Main sentiment analysis pipeline
├── setup_hbase.py         # HBase table setup
├── setup_twitter.py       # Twitter API setup helper
├── docker-compose.yml     # HBase infrastructure
├── models/                # Pre-trained ML models
│   ├── logistic_regression_model.pkl
│   ├── naive_bayes_model.pkl
│   └── tfidf_vectorizer.pkl
└── README.md             # This file
```

## 🔧 Configuration Options

### Twitter API Settings (config.py)
- `SEARCH_KEYWORDS`: Keywords to track
- `LANGUAGE`: Language filter (default: "en")
- `TWEET_COUNT`: Tweets per API request (default: 100)

### HBase Settings
- Host: `localhost`
- Port: `9090`
- Table: `twitter_sentiment`
- Column Families:
  - `meta`: Timestamps and metadata
  - `text`: Original and cleaned text
  - `analysis`: Sentiment analysis results

## 🐛 Troubleshooting

### Common Issues:

1. **Twitter API Rate Limits**
   - The system automatically handles rate limits with retry logic
   - Wait 60 seconds between retries

2. **HBase Connection Issues**
   ```bash
   docker-compose logs hbase
   docker-compose restart hbase
   ```

3. **No Tweets Found**
   - Check your Twitter API credentials
   - Verify your search keywords
   - Ensure your Twitter Developer account has proper permissions

4. **Model Loading Errors**
   - Ensure all model files exist in the `models/` directory
   - Check for scikit-learn version compatibility

### Debug Commands:
```bash
# Check HBase status
docker-compose ps

# View HBase logs
docker-compose logs -f hbase

# Test HBase connection
python -c "import happybase; conn = happybase.Connection('localhost', 9090); print('Connected!'); conn.close()"

# Test Twitter API
python -c "import tweepy; client = tweepy.Client(bearer_token='your_bearer_token'); print('API Connected!')"
```

## 📈 Scaling & Production

For production deployment:

1. **Use environment variables** for API credentials
2. **Implement proper logging** with log rotation
3. **Add monitoring** with health checks
4. **Use Redis** for caching and rate limiting
5. **Deploy HBase cluster** instead of single node
6. **Add authentication** and API security

## 📝 API Reference

### HBase Schema
```json
{
  "row_key": "uuid-string",
  "meta:timestamp": "unix-timestamp",
  "text:original": "original tweet text",
  "text:clean": "cleaned tweet text",
  "analysis:sentiment_lr": "0|1",
  "analysis:sentiment_nb": "0|1"
}
```

### Twitter API v2 Fields Used
- `tweet_fields`: created_at, text, author_id, lang
- `max_results`: Configurable (default: 100)
- `query`: OR-combined keywords
- `lang`: Language filter

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

## 📄 License

This project is for educational purposes. Ensure compliance with Twitter's Developer Agreement and Terms of Service.

## 🙏 Acknowledgments

- Twitter Developer API
- Apache HBase
- Scikit-learn
- Tweepy library

---

**Happy sentiment analyzing! 🚀**
