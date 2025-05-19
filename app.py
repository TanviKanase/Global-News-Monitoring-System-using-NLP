from flask import Flask, render_template, jsonify
import requests
from datetime import datetime, timedelta
import pytz
import spacy
from textblob import TextBlob

app = Flask(__name__)

API_KEY = '85fe66fbb038480ea399a4d271d8a5c6'
NEWS_API_URL = "https://newsapi.org/v2/everything"  # 'everything' endpoint for global news

# Timezone for India (Asia/Kolkata)
india_tz = pytz.timezone('Asia/Kolkata')

# Load the NLP model
nlp = spacy.load("en_core_web_sm")

def analyze_article(article):
    """
    Analyze a news article for sentiment and criticality.
    Returns a dictionary with sentiment, entities, and criticality.
    """
    title = article.get('title', '')
    description = article.get('description', '')
    content = f"{title} {description}"

    sentiment = TextBlob(content).sentiment.polarity  

    doc = nlp(content)
    entities = [ent.text for ent in doc.ents]

    critical_keywords = ["pandemic", "war", "crisis", "attack", "disaster"]
    is_critical = (
        any(keyword in content.lower() for keyword in critical_keywords) or
        any(ent.lower() in critical_keywords for ent in entities) or
        sentiment < -0.3
    )

    return {
        "sentiment": sentiment,
        "entities": entities,
        "is_critical": is_critical
    }

@app.route('/')
def index():
    """Render the homepage."""
    return render_template('index.html')

@app.route('/fetch_news')
def fetch_news():
    """Fetch general news and apply NLP analysis."""
    today = datetime.now(india_tz)  # Get current time in IST
    one_days_ago = today - timedelta(days=1)  # Get the date 5 days ago

    # Parameters for fetching news
    params = {
        'apiKey': API_KEY,
        'q': 'breaking news',  # Query for general news
        'from': one_days_ago.strftime('%Y-%m-%d'),  # News from 5 days ago
        'to': today.strftime('%Y-%m-%d'),  # News until today
        'sortBy': 'publishedAt',
        'language': 'en',
        'pageSize': 100
    }

    response = requests.get(NEWS_API_URL, params=params)
    if response.status_code == 200:
        news_data = response.json()
        if 'articles' in news_data:
            for article in news_data['articles']:
                article['analysis'] = analyze_article(article)
            return jsonify(news_data['articles'])
        else:
            return jsonify({'error': 'No articles found'}), 404
    else:
        return jsonify({'error': 'Failed to fetch news'}), response.status_code

@app.route('/fetch_critical_news')
def fetch_critical_news():
    """Fetch critical news based on NLP analysis."""
    today = datetime.now(india_tz)  # Get current time in IST
    one_days_ago = today - timedelta(days=1)  # Get the date 5 days ago

    # Parameters for fetching critical news
    params = {
        'apiKey': API_KEY,
        'q': 'pandemic OR war OR crisis OR attack OR disaster',
        'from': one_days_ago.strftime('%Y-%m-%d'),
        'to': today.strftime('%Y-%m-%d'),
        'sortBy': 'publishedAt',
        'language': 'en',
        'pageSize': 10
    }

    response = requests.get(NEWS_API_URL, params=params)
    if response.status_code == 200:
        news_data = response.json()
        if 'articles' in news_data:
            critical_articles = [
                article for article in news_data['articles']
                if analyze_article(article)['is_critical']
            ]
            return jsonify(critical_articles[:3])
        else:
            return jsonify({'error': 'No critical articles found'}), 404
    else:
        return jsonify({'error': 'Failed to fetch critical news'}), response.status_code

if __name__ == '__main__':
    app.run(debug=True)
