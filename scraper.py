import time
import requests
from bs4 import BeautifulSoup
from urllib.parse import quote
from utils import get_random_user_agent
from logger import logger
from selenium.common.exceptions import TimeoutException, WebDriverException

def check_platform(session, driver, platform, username):
    """Check a single platform for the given username"""
    try:
        url = platform['url'].format(quote(username))
        headers = {
            'User-Agent': get_random_user_agent()
        }
        
        if platform['method'] == 'requests':
            try:
                response = session.get(url, headers=headers, timeout=10)
                if response.status_code == 200:
                    soup = BeautifulSoup(response.text, 'html.parser')
                    
                    not_found_indicators = [
                        "page not found", "doesn't exist", "not found", 
                        "doesn't have", "no longer available", "error", "404",
                        "sorry, this page isn't available", "this page could not be found"
                    ]
                    
                    page_text = soup.get_text().lower()
                    if any(indicator in page_text for indicator in not_found_indicators):
                        return False, {}
                    
                    return True, {'bio': '', 'posts_count': 0}
                elif response.status_code == 404:
                    return False, {}
                else:
                    logger.warning(f"Unexpected status code {response.status_code} for {platform['name']}")
                    return False, {}
            except requests.exceptions.Timeout:
                logger.error(f"Request timeout for {platform['name']}")
                return False, {}
            except requests.exceptions.RequestException as e:
                logger.error(f"Request error for {platform['name']}: {e}")
                return False, {}
                
        elif platform['method'] == 'selenium':
            if not driver:
                logger.error(f"Selenium driver is not initialized. Cannot check {platform['name']}")
                return False, {}
                
            try:
                driver.get(url)
                time.sleep(2)  # Wait for page to load
                
                page_source = driver.page_source.lower()
                not_found_indicators = [
                    "page not found", "doesn't exist", "not found", 
                    "doesn't have", "no longer available", "error", "404"
                ]
                
                if any(indicator in page_source for indicator in not_found_indicators):
                    return False, {}
                    
                return True, {'bio': '', 'posts_count': 0}
            except TimeoutException:
                logger.error(f"Selenium timeout for {platform['name']}")
                return False, {}
            except WebDriverException as e:
                logger.error(f"WebDriver exception for {platform['name']}: {e}")
                return False, {}
            except Exception as e:
                logger.error(f"Selenium error for {platform['name']}: {e}")
                return False, {}
            
        else:
            logger.error(f"Unknown method '{platform['method']}' for {platform['name']}")
            return False, {}
            
    except Exception as e:
        logger.error(f"Error checking {platform['name']}: {e}")
        return False, {}
