"""Retry Decorator Module
========================
Automatic retry with exponential backoff.
"""

import time
import random
from functools import wraps
from typing import Callable, Optional


class RetryExhaustedError(Exception):
    """Raised when all retries are exhausted."""
    pass


def retry(
    max_attempts: int = 3,
    delay: float = 1.0,
    backoff: float = 2.0,
    exceptions: tuple = (Exception,),
    on_retry: Optional[Callable] = None
):
    """
    Retry decorator with exponential backoff.
    
    Args:
        max_attempts: Maximum number of attempts
        delay: Initial delay between retries (seconds)
        backoff: Multiplier for delay after each retry
        exceptions: Tuple of exceptions to catch
        on_retry: Callback function called on each retry
    """
    def decorator(func: Callable) -> Callable:
        @wraps(func)
        def wrapper(*args, **kwargs):
            current_delay = delay
            
            for attempt in range(1, max_attempts + 1):
                try:
                    return func(*args, **kwargs)
                except exceptions as e:
                    if attempt == max_attempts:
                        raise RetryExhaustedError(
                            f"Failed after {max_attempts} attempts. Last error: {e}"
                        ) from e
                    
                    if on_retry:
                        on_retry(attempt, max_attempts, e)
                    
                    # Add jitter to prevent thundering herd
                    jitter = random.uniform(0, 0.1 * current_delay)
                    sleep_time = current_delay + jitter
                    
                    print(f"[Retry] Attempt {attempt}/{max_attempts} failed: {e}")
                    print(f"[Retry] Waiting {sleep_time:.2f}s before retry...")
                    time.sleep(sleep_time)
                    
                    current_delay *= backoff
            
            return None  # Should never reach here
        return wrapper
    return decorator


def retry_llm_call(func: Callable) -> Callable:
    """Special retry for LLM API calls."""
    return retry(
        max_attempts=3,
        delay=2.0,
        backoff=2.0,
        exceptions=(Exception,),
        on_retry=lambda attempt, max_attempts, error: print(
            f"[LLM Retry] Attempt {attempt}/{max_attempts} failed: {error}"
        )
    )(func)


def retry_tool_call(func: Callable) -> Callable:
    """Special retry for tool calls."""
    return retry(
        max_attempts=2,
        delay=1.0,
        backoff=1.5,
        exceptions=(Exception,),
        on_retry=lambda attempt, max_attempts, error: print(
            f"[Tool Retry] Attempt {attempt}/{max_attempts} failed: {error}"
        )
    )(func)