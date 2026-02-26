import os
from github import Github, Auth
from src.utils.logger import logger

def get_github_client() -> Github:
    """
    Validation and initialization of the GitHub client using GITHUB_TOKEN directly from environment.
    """
    token = os.getenv("GITHUB_TOKEN")
    if not token:
        logger.error("GITHUB_TOKEN environment variable is not set.")
        raise ValueError("GITHUB_TOKEN environment variable is required.")
    
    auth = Auth.Token(token)
    g = Github(auth=auth)
    
    # Quick validation check (optional, but good for fail-fast)
    try:
        user = g.get_user()
        # logger.info(f"Authenticated as GitHub user: {user.login}")
    except Exception as e:
        logger.error(f"Failed to authenticate with GitHub: {e}")
        raise
        
    return g
