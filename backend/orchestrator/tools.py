import os
import httpx
import asyncio
from typing import Optional
from functools import wraps
from datetime import datetime, timedelta
from langchain_core.tools import tool
from shared_protocol.schemas import AgentRequest

# Service URLs (Environment variables injected by Docker/Azure)
RESEARCHER_URL = os.getenv("RESEARCHER_URL", "http://researcher:8000")
JUDGE_URL = os.getenv("JUDGE_URL", "http://judge:8000")
CREATOR_URL = os.getenv("CREATOR_URL", "http://creator:8000")

# Retry configuration
MAX_RETRIES = 3
INITIAL_RETRY_DELAY = 1  # seconds
MAX_RETRY_DELAY = 10  # seconds

def retry_async(max_retries: int = MAX_RETRIES, 
               initial_delay: float = INITIAL_RETRY_DELAY, 
               max_delay: float = MAX_RETRY_DELAY):
    """Decorator for retrying async functions with exponential backoff"""
    def decorator(func):
        @wraps(func)
        async def wrapper(*args, **kwargs):
            delay = initial_delay
            last_exception = None
            
            for attempt in range(max_retries):
                try:
                    return await func(*args, **kwargs)
                except Exception as e:
                    last_exception = e
                    if attempt == max_retries - 1:  # Last attempt
                        break
                        
                    # Calculate next delay with exponential backoff and jitter
                    delay = min(delay * 2, max_delay)
                    jitter = delay * 0.1  # Add 10% jitter
                    sleep_time = delay + (jitter * (0.5 - (hash(f"{datetime.now()}") % 1000) / 1000))
                    
                    print(f"Attempt {attempt + 1} failed: {str(e)}. Retrying in {sleep_time:.2f}s...")
                    await asyncio.sleep(sleep_time)
            
            # If we get here, all retries failed
            print(f"All {max_retries} attempts failed. Last error: {str(last_exception)}")
            raise last_exception
        return wrapper
    return decorator

async def make_service_request(url: str, payload: dict, timeout: float = 30.0) -> dict:
    """Helper function to make HTTP requests with retry logic"""
    async with httpx.AsyncClient(timeout=timeout) as client:
        resp = await client.post(url, json=payload)
        resp.raise_for_status()
        return resp.json()

@retry_async()
async def call_with_retry(url: str, payload: dict, service_name: str) -> str:
    """Make an HTTP request with retry logic"""
    try:
        result = await make_service_request(url, payload)
        return result['result']
    except httpx.HTTPStatusError as e:
        if e.response.status_code == 404:
            raise Exception(f"{service_name} service endpoint not found (404). Check if the service is running and the endpoint is correct.")
        elif e.response.status_code >= 500:
            raise Exception(f"{service_name} service error: {e.response.status_code} {e.response.text}")
        raise
    except httpx.RequestError as e:
        raise Exception(f"Failed to connect to {service_name} service: {str(e)}")

@tool
async def call_researcher(topic: str) -> str:
    """
    Call the Researcher Agent to gather information on a specific topic.
    Use this tool first to get facts.
    """
    req = AgentRequest(task=topic)
    return await call_with_retry(
        f"{RESEARCHER_URL}/process",
        req.model_dump(),
        "Researcher"
    )

@tool
async def call_judge(draft_content: str) -> str:
    """
    Call the Judge Agent to evaluate a draft or research notes.
    Use this to ensure quality before final creation.
    """
    req = AgentRequest(task=draft_content)
    return await call_with_retry(
        f"{JUDGE_URL}/process",
        req.model_dump(),
        "Judge"
    )

@tool
async def call_creator(instructions: str, research_context: str) -> str:
    """
    Call the Creator Agent to write the final markdown course.
    Provide specific instructions and the research context found earlier.
    """
    req = AgentRequest(task=instructions, context={"research": research_context})
    return await call_with_retry(
        f"{CREATOR_URL}/process",
        req.model_dump(),
        "Creator"
    )