import random
import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry
from config import Config

def get_random_user_agent():
    """Return a random user agent to avoid detection"""
    return random.choice(Config.USER_AGENTS)

def create_session():
    """Create a requests session with retry logic"""
    session = requests.Session()
    
    # Define retry strategy
    retry_strategy = Retry(
        total=3,
        backoff_factor=0.5,
        status_forcelist=[429, 500, 502, 503, 504],
        allowed_methods=["GET", "POST"]
    )
    
    # Create adapter with retry strategy
    adapter = HTTPAdapter(max_retries=retry_strategy, pool_connections=50, pool_maxsize=50)
    
    # Mount adapter to session
    session.mount("http://", adapter)
    session.mount("https://", adapter)
    
    return session
