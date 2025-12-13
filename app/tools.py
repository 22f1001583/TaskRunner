from langchain_core.tools import tool
from playwright.sync_api import sync_playwright
import requests
import os

@tool
def read_url(url: str) -> str:
    """
    Reads the text content of a URL using a headless browser. 
    Use this to get the problem description from the quiz page.
    """
    try:
        with sync_playwright() as p:
            browser = p.chromium.launch(headless=True)
            page = browser.new_page()
            page.goto(url)
            text = page.inner_text("body") 
            browser.close()
            return text
    except Exception as e:
        return f"Error reading URL: {e}"

@tool
def download_file(url: str, filename: str) -> str:
    """
    Downloads a file from a URL to the local filesystem. 
    Returns the absolute path to the downloaded file.
    """
    try:
        response = requests.get(url)
        response.raise_for_status()
        path = os.path.join(os.getcwd(), filename)
        with open(path, "wb") as f:
            f.write(response.content)
        return path
    except Exception as e:
        return f"Error downloading file: {e}"
