import time
import functools
from typing import Any, Callable, TypeVar, cast
from github import GithubException, RateLimitExceededException
from .logger import logger

F = TypeVar("F", bound=Callable[..., Any])

def rate_limit_retry(max_retries: int = 3, delay: float = 1.0) -> Callable[[F], F]:
    """
    Decorator to handle GitHub API rate limits and transient errors.
    If a rate limit is hit, it waits and retries.
    """
    def decorator(func: F) -> F:
        @functools.wraps(func)
        def wrapper(*args: Any, **kwargs: Any) -> Any:
            retries = 0
            while retries < max_retries:
                try:
                    return func(*args, **kwargs)
                except RateLimitExceededException:
                    logger.warning("GitHub API rate limit exceeded. Waiting for reset...")
                    # In a real app, we might check core.reset_timestamp, 
                    # but for now we back off significantly.
                    time.sleep(60) 
                    retries += 1
                except GithubException as e:
                    if e.status in [500, 502, 503, 504]:
                        logger.warning(f"GitHub API transient error {e.status}. Retrying...")
                        time.sleep(delay * (2 ** retries))
                        retries += 1
                    else:
                        raise
                except Exception as e:
                    logger.error(f"Unexpected error in {func.__name__}: {str(e)}")
                    raise
            raise Exception(f"Max retries exceeded for {func.__name__}")
        return cast(F, wrapper)
    return decorator
