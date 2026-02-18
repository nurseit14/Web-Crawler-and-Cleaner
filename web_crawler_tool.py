import requests
from bs4 import BeautifulSoup
from langchain.tools import BaseTool
from typing import Optional, Type, ClassVar
from pydantic import BaseModel, Field
from typing import cast
try:
    # Optional dependency; used as a fallback when requests-html fails
    from playwright.sync_api import sync_playwright
    _HAS_PLAYWRIGHT = True
except Exception:  
    _HAS_PLAYWRIGHT = False

class ScrapeWebsiteInput(BaseModel):
    target_url: str = Field(description="The URL of the website to scrape. Must be a valid http or https URL.")
    render_js: bool = Field(default=False, description="Set true to render JavaScript (uses a headless browser).")
    wait_seconds: int = Field(default=8, description="Seconds to wait after JS render before extracting text.")

class ScrapeWebsiteTool(BaseTool):
    name: ClassVar[str] = "scrape_website"
    description: ClassVar[str] = "Fetches and extracts clean text content from a given URL. Use this when you need to read the content of a webpage."
    args_schema: ClassVar[Type[BaseModel]] = ScrapeWebsiteInput

    def _run(self, target_url: str, render_js: bool = False, wait_seconds: int = 8) -> str:
        try:
            headers = {
                "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0 Safari/537.36"
            }
            content: Optional[bytes] = None
            if render_js:
                try:
                    from requests_html import HTMLSession
                    session = HTMLSession()
                    r = session.get(target_url, headers=headers, timeout=20)
                    r.html.render(retries=2, sleep=wait_seconds, timeout=20)
                    content = r.html.html.encode("utf-8", errors="ignore")
                except Exception:
                    if not _HAS_PLAYWRIGHT:
                        response = requests.get(target_url, headers=headers, timeout=20)
                        response.raise_for_status()
                        content = response.content
                    else:
                        with sync_playwright() as p:
                            browser = p.chromium.launch(headless=True)
                            page = browser.new_page(user_agent=headers["User-Agent"]) 
                            page.goto(target_url, wait_until="networkidle", timeout=30000)
                            if wait_seconds and wait_seconds > 0:
                                page.wait_for_timeout(wait_seconds * 1000)
                            html = page.content()
                            browser.close()
                        content = html.encode("utf-8", errors="ignore")
            else:
                response = requests.get(target_url, headers=headers, timeout=20)
                response.raise_for_status()
                content = response.content

            soup = BeautifulSoup(content, 'lxml')

            for element in soup(["script", "style", "nav", "footer", "header"]):
                element.decompose()

            text = soup.get_text(separator="\n", strip=True)
            lines = [line.strip() for line in text.splitlines() if line.strip()]
            clean_text = "\n".join(lines)

            max_chars = 8000
            if len(clean_text) > max_chars:
                clean_text = clean_text[:max_chars] + "\n\n... [TRUNCATED]"

            return clean_text

        except Exception as e:
            return f"Error scraping {target_url}: {str(e)}"

    async def _arun(self, target_url: str, render_js: bool = False, wait_seconds: int = 8):
        raise NotImplementedError("ScrapeWebsiteTool does not support async")