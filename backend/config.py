import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    # Reddit API
    REDDIT_CLIENT_ID = os.getenv('REDDIT_CLIENT_ID', '')
    REDDIT_CLIENT_SECRET = os.getenv('REDDIT_CLIENT_SECRET', '')
    REDDIT_USER_AGENT = os.getenv('REDDIT_USER_AGENT', 'RedditMonitor/1.0')

    # Email
    EMAIL_ENABLED = os.getenv('EMAIL_ENABLED', 'false').lower() == 'true'
    SMTP_SERVER = os.getenv('SMTP_SERVER', 'smtp.gmail.com')
    SMTP_PORT = int(os.getenv('SMTP_PORT', '587'))
    SMTP_USERNAME = os.getenv('SMTP_USERNAME', '')
    SMTP_PASSWORD = os.getenv('SMTP_PASSWORD', '')
    EMAIL_TO = os.getenv('EMAIL_TO', '')

    # Server
    # 支持Render的PORT环境变量（优先级高于FLASK_PORT）
    FLASK_PORT = int(os.getenv('PORT', os.getenv('FLASK_PORT', '5000')))
    FLASK_DEBUG = os.getenv('FLASK_DEBUG', 'true').lower() == 'true'

    # Monitor
    CHECK_INTERVAL = int(os.getenv('CHECK_INTERVAL', '60'))

    # Data
    DATA_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'data')
    RESULTS_FILE = os.path.join(DATA_DIR, 'results.json')
    CONFIG_FILE = os.path.join(DATA_DIR, 'monitor_config.json')
