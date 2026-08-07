import time
from urllib.parse import quote
from scraper import check_platform
from logger import logger

def perform_search(username, platforms, session, driver, delay_time, 
                  progress_callback, result_callback, completion_callback):
    """
    Orchestrates the search process across multiple platforms.
    Calls callbacks to decouple business logic from UI updates.
    """
    results = []
    
    for i, platform in enumerate(platforms):
        # Update progress
        if progress_callback:
            progress_callback(i + 1, len(platforms), platform['name'])
        
        try:
            # Respect delay
            time.sleep(delay_time)
            
            exists, profile_data = check_platform(session, driver, platform, username)
            
            if exists:
                profile_url = platform['url'].format(quote(username))
                last_updated = time.strftime("%Y-%m-%d %H:%M")
                status = 'Found'
                
                if result_callback:
                    result_callback(platform['name'], status, profile_url, last_updated)
            else:
                profile_url = ''
                last_updated = time.strftime("%Y-%m-%d %H:%M")
                status = 'Not Found'
                
                if result_callback:
                    result_callback(platform['name'], status, profile_url, last_updated)
                    
            result = {
                'platform': platform['name'],
                'status': status,
                'url': profile_url,
                'last_updated': last_updated,
                'data': profile_data
            }
            results.append(result)
                
        except Exception as e:
            logger.error(f"Error checking {platform['name']}: {e}")
            profile_url = ''
            last_updated = time.strftime("%Y-%m-%d %H:%M")
            status = 'Error'
            
            if result_callback:
                result_callback(platform['name'], status, profile_url, last_updated)
                
            result = {
                'platform': platform['name'],
                'status': status,
                'url': profile_url,
                'last_updated': last_updated,
                'data': {}
            }
            results.append(result)
    
    # Notify completion
    if completion_callback:
        completion_callback(results)
    
    return results
