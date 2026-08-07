def get_basic_dorks(username):
    """Return basic Google dorking queries"""
    return [
        f'intext:"{username}"',
        f'inurl:"{username}"',
        f'site:github.com "{username}"',
        f'site:twitter.com "{username}"',
        f'site:linkedin.com "{username}"',
        f'"{username}" filetype:pdf',
        f'"{username}" @gmail.com',
    ]

def get_advanced_dorks(username):
    """Return advanced Google dorking queries with descriptions"""
    return [
        ("Find exact username mentions", f'intext:"{username}"'),
        ("Find in URLs", f'inurl:"{username}"'),
        ("Find on GitHub", f'site:github.com "{username}"'),
        ("Find on Twitter", f'site:twitter.com "{username}"'),
        ("Find on LinkedIn", f'site:linkedin.com "{username}"'),
        ("Find PDF files", f'"{username}" filetype:pdf'),
        ("Find documents", f'"{username}" filetype:doc OR filetype:docx'),
        ("Find spreadsheets", f'"{username}" filetype:xls OR filetype:xlsx'),
        ("Find presentations", f'"{username}" filetype:ppt OR filetype:pptx'),
        ("Find potential email addresses", f'"{username}" @gmail.com OR @yahoo.com OR @hotmail.com'),
        ("Find on social media", f'site:facebook.com OR site:instagram.com OR site:tiktok.com "{username}"'),
        ("Find on forums", f'site:reddit.com OR site:quora.com "{username}"'),
        ("Find on code repositories", f'site:github.com OR site:gitlab.com OR site:bitbucket.org "{username}"'),
    ]
