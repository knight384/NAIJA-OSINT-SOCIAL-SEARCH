from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager
from selenium.common.exceptions import WebDriverException
from logger import logger

def setup_driver():
    """Initializes and returns a headless Selenium WebDriver"""
    try:
        logger.info("Initializing Selenium Chrome WebDriver...")
        chrome_options = Options()
        chrome_options.add_argument("--headless")  # Run in background
        chrome_options.add_argument("--no-sandbox")
        chrome_options.add_argument("--disable-dev-shm-usage")
        chrome_options.add_argument("--disable-gpu")
        chrome_options.add_argument("--window-size=1920,1080")
        
        service = Service(ChromeDriverManager().install())
        driver = webdriver.Chrome(service=service, options=chrome_options)
        driver.set_page_load_timeout(20) # Prevent hanging
        logger.info("Selenium WebDriver initialized successfully.")
        return driver
        
    except (WebDriverException, Exception) as e:
        logger.error(f"Could not initialize Chrome driver: {e}")
        logger.info("Falling back to requests-only mode for platforms")
        return None
