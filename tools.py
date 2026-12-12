from langchain.tools import tool 
import requests 
from bs4 import BeautifulSoup
from tavily import TavilyClient
import os 
from dotenv import load_dotenv
from rich import print
load_dotenv(os.path.join(os.path.dirname(__file__), ".env"), override=True)

tavily = TavilyClient(api_key=os.getenv("TAVILY_API_KEY"))

@tool
def web_search(query: str) -> str:
    "search the web from info"
    result = tavily.search(query=query, max_results=2)

    out = []
    for r in result['results']:
        out.append(
            f"Title: {r['title']}\nURL: {r['url']}\nSnippet: {r['content'][:300]}\n"
        )
    return "\n".join(out)

#print(web_search.invoke("what are the recent news of war?"))

@tool
def scrape_url(url: str) -> str:
    "scrape return clear text"
    try:
        resp = requests.get(url, timeout=5, headers={"User-Agent": "Mozilla/5.0"})
        soup = BeautifulSoup(resp.text, "html.parser")
        for tag in soup(["script", "style", "nav", "footer"]):
            tag.decompose()
        return soup.get_text(separator=" ", strip=True)[:300]
    except Exception as e:
        return f"could not scrape URL: {str(e)}"

#print(scrape_url.invoke("https://en.wikipedia.org/wiki/Moonshot_AI"))


    




