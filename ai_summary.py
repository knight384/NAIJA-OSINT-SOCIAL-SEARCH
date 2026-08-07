import openai
from logger import logger

def generate_summary(username, results, api_key=None):
    """Generate an AI summary using OpenAI or OpenRouter"""
    if not results:
        return f"No profiles found for username '{username}' across the searched platforms."
        
    if not api_key:
        # Fallback summary without OpenAI
        found_results = [r for r in results if r.get('status') == 'Found']
        platform_list = ", ".join([r['platform'] for r in found_results])
        return f"Found {len(found_results)} profiles for '{username}' on: {platform_list}.\n\nTo get AI-powered insights, add your API key in the sidebar."
    
    try:
        openai.api_key = api_key
        
        # Configure for OpenRouter if key appears to be from OpenRouter
        if api_key.startswith("sk-or-"):
            openai.api_base = "https://openrouter.ai/api/v1"
            model_name = "openai/gpt-3.5-turbo" # Or any openrouter equivalent
        else:
            # Default OpenAI
            openai.api_base = "https://api.openai.com/v1"
            model_name = "gpt-3.5-turbo"
            
        # Prepare data for AI analysis
        platforms_found = [r['platform'] for r in results if r.get('status') == 'Found']
        if not platforms_found:
            return f"No profiles found for username '{username}' across the searched platforms."
        platforms_str = ", ".join(platforms_found)
        
        # Create prompt for OpenAI
        prompt = f"""
        Analyze the social media presence of username '{username}' found on these platforms: {platforms_str}.
        Provide a concise summary of what this might indicate about the person's interests, professional focus, 
        and online behavior. Also suggest what other platforms they might be on.
        """
        
        # Call API
        response = openai.ChatCompletion.create(
            model=model_name,
            messages=[
                {"role": "system", "content": "You are a digital footprint analyst. Provide insightful analysis about social media presence."},
                {"role": "user", "content": prompt}
            ],
            max_tokens=500,
            temperature=0.7
        )
        
        return response.choices[0].message.content.strip()
        
    except Exception as e:
        logger.error(f"Error generating AI summary: {e}")
        # Re-raise so app.py can catch it and display a proper Streamlit error
        raise RuntimeError(f"AI Provider error: {str(e)}")
