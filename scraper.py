import requests
from bs4 import BeautifulSoup
from groq import Groq
import json
import re
from urllib.parse import urlparse, urlencode, parse_qs
import time


class SmartScraper:
    def __init__(self, api_key: str, fields: list, delay: float = 1.0):
        self.api_key = api_key
        self.fields = fields
        self.delay = delay
        self.client = Groq(api_key=api_key) if api_key else None
        self.session = requests.Session()
        self.session.headers.update({
            "User-Agent": (
                "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                "AppleWebKit/537.36 (KHTML, like Gecko) "
                "Chrome/120.0.0.0 Safari/537.36"
            ),
            "Accept-Language": "en-US,en;q=0.9",
        })
    
    def fetch_page(self, url: str):
        try:
            response = self.session.get(url, timeout=15)
            response.raise_for_status()
            return response.text # Returns the html code
        except Exception as e:
            print(f"Fetch error: {e}")
            return None

    def get_page_url(self, base_url: str, page_num: int) -> str:
        if page_num == 1:
            return base_url

        parsed = urlparse(base_url)

        if "books.toscrape.com" in base_url:
            return f"https://books.toscrape.com/catalogue/page-{page_num}.html"

        if re.search(r'/page/\d+', parsed.path):
            new_path = re.sub(r'/page/\d+', f'/page/{page_num}', parsed.path)
            return parsed._replace(path=new_path).geturl()

        qs = parse_qs(parsed.query)
        if 'page' in qs or 'p' in qs:
            param = 'page' if 'page' in qs else 'p'
            qs[param] = [str(page_num)]
            new_query = urlencode(qs, doseq=True)
            return parsed._replace(query=new_query).geturl()

        sep = '&' if parsed.query else '?'
        return f"{base_url}{sep}page={page_num}"

    def extract_fields(self, html: str, page_url: str, page_num: int) -> list:
        if self.client:
            return self._ai_extract(html, page_url)
        return self._rule_based_extract(html, page_url)

    def _ai_extract(self, html: str, page_url: str) -> list:
        soup = BeautifulSoup(html, "html.parser")
        for tag in soup(["script", "style", "nav", "footer", "head", "noscript"]):
            tag.decompose()

        clean_text = soup.get_text(separator="\n", strip=True)[:6000]
        trimmed_html = str(soup)[:8000]
        fields_str = "\n".join(f"- {f}" for f in self.fields)

        prompt = f"""You are a structured data extraction assistant.
                Page URL: {page_url}
                Extract ALL items from this page with these fields:
                {fields_str}
                HTML:
                {trimmed_html}
                TEXT:
               {clean_text}
               Rules:
              - Return ONLY a valid JSON array
              - Each item is an object with the field names as keys
              - Use null if a field is missing
              - No explanation, no markdown, just the JSON array starting with [ and ending with ]"""
    
        try:
            message = self.client.chat.completions.create(
                model="llama-3.3-70b-versatile",
                max_tokens=4096,
                messages=[{"role": "user", "content": prompt}]
            )
            
            response_text = message.choices[0].message.content.strip()
            match = re.search(r'\[.*\]', response_text, re.DOTALL)
            if match:
                records = json.loads(match.group(0))
                for r in records:
                    r['_source_page'] = page_url
                return records if isinstance(records, list) else []
            return []
        except Exception as e:
            print(f"AI extract error: {e}")
            return []

    def _rule_based_extract(self, html: str, page_url: str) -> list:
        soup = BeautifulSoup(html, "html.parser")
        records = []

        containers = (
            soup.find_all("article") or
            soup.find_all("li", class_=re.compile(r'product|item|card|result', re.I)) or
            soup.find_all("div", class_=re.compile(r'product|item|card|result|listing', re.I)) or
            soup.find_all("tr")[1:]
        )

        if not containers:
            record = {"_source_page": page_url}
            for field in self.fields:
                record[field] = self._fuzzy_find(soup, field)
            records.append(record)
            return records

        for container in containers[:50]:
            record = {"_source_page": page_url}
            for field in self.fields:
                record[field] = self._fuzzy_find(container, field)
            if any(v for k, v in record.items() if k != "_source_page"):
                records.append(record)

        return records

    def _fuzzy_find(self, el, field: str):
        f = field.lower().replace(" ", "")

        if any(k in f for k in ["price", "cost"]):
            tag = el.find(class_=re.compile(r'price|cost', re.I))
            return tag.get_text(strip=True) if tag else None

        if any(k in f for k in ["title", "name", "heading"]):
            for h in ["h1", "h2", "h3", "h4"]:
                tag = el.find(h)
                if tag:
                    return tag.get_text(strip=True)

        if any(k in f for k in ["image", "img", "photo"]):
            tag = el.find("img")
            return tag.get("src") if tag else None

        if any(k in f for k in ["link", "url", "href"]):
            tag = el.find("a")
            return tag.get("href") if tag else None

        if any(k in f for k in ["rating", "star"]):
            tag = el.find(class_=re.compile(r'rating|star', re.I))
            return tag.get_text(strip=True) if tag else None

        if any(k in f for k in ["description", "summary"]):
            tag = el.find("p")
            return tag.get_text(strip=True) if tag else None

        tag = el.find(class_=re.compile(f[:5], re.I))
        return tag.get_text(strip=True) if tag else None
