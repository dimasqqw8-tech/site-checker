import time
from collections import deque
from urllib.parse import urljoin, urlparse, urldefrag

import requests
from bs4 import BeautifulSoup

from models import Page


class Crawler:
    """Обходить сайт в межах одного домену і віддає сторінки по одній."""

    def __init__(self, start_url: str, max_pages: int = 10):
        self.start_url = start_url
        self.max_pages = max_pages                       # ліміт сторінок
        self._domain = urlparse(start_url).netloc        # напр. "localhost:8000"

    def crawl(self):
        """Генератор: кожна знайдена сторінка віддається через yield."""
        queue = deque([self.start_url])    # черга сторінок, які треба відвідати
        seen = {self.start_url}            # вже бачені адреси (щоб не ходити по колу)
        count = 0
        while queue and count < self.max_pages:
            url = queue.popleft()          # беремо першу з черги
            page = self._fetch(url)
            if page is None:               # недоступна або не HTML — пропускаємо
                continue
            count += 1
            yield page
            for link in self._same_domain_links(page):
                if link not in seen:
                    seen.add(link)
                    queue.append(link)

    def _fetch(self, url: str) -> Page | None:
        """Завантажує сторінку. Повертає None, якщо це помилка або не HTML."""
        start = time.time()
        try:
            resp = requests.get(url, timeout=10,
                                headers={"User-Agent": "SiteChecker/0.1"})
        except requests.RequestException:
            return None
        if resp.status_code >= 400 or "text/html" not in resp.headers.get("Content-Type", ""):
            return None
        return Page(url=url, status=resp.status_code,
                    html=resp.text, load_time=time.time() - start)

    def _same_domain_links(self, page: Page) -> list[str]:
        """Посилання тільки з нашого домену, без #якорів."""
        links = []
        soup = BeautifulSoup(page.html, "html.parser")
        for a in soup.find_all("a", href=True):
            full, _ = urldefrag(urljoin(page.url, a["href"]))   # прибираємо #частину
            parsed = urlparse(full)
            if parsed.scheme in ("http", "https") and parsed.netloc == self._domain:
                links.append(full)
        return links