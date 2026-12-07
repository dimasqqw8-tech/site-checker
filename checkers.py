from abc import ABC, abstractmethod
from urllib.parse import urljoin, urlparse

import requests
from bs4 import BeautifulSoup

from models import Page, Issue


class BaseChecker(ABC):
    """Абстрактний перевіряльник. Сам нічого не перевіряє,
    лише задає 'контракт': кожен нащадок МУСИТЬ мати check()."""

    name = "base"

    @abstractmethod
    def check(self, page: Page) -> list[Issue]:
        """Перевіряє сторінку, повертає список проблем (може бути порожній)."""
        ...

    # спільний допоміжний метод для всіх нащадків
    def _soup(self, page: Page) -> BeautifulSoup:
        return BeautifulSoup(page.html, "html.parser")


class TitleChecker(BaseChecker):
    """Перевіряє, чи є у сторінки заголовок <title>."""

    name = "title"

    def check(self, page: Page) -> list[Issue]:
        title = self._soup(page).title
        if title is None or not title.get_text(strip=True):
            return [Issue(
                url=page.url,
                kind="NO_TITLE",
                message="Сторінка не має заголовка <title>",
                fix="Додай у <head> тег <title>Назва сторінки</title> — "
                    "його бачать у вкладці браузера і в Google",
            )]
        return []


class ImageAltChecker(BaseChecker):
    """Шукає картинки без атрибута alt (погано для доступності і SEO)."""

    name = "img-alt"

    def check(self, page: Page) -> list[Issue]:
        issues = []
        for img in self._soup(page).find_all("img"):
            if not img.get("alt"):
                issues.append(Issue(
                    url=page.url,
                    kind="IMG_NO_ALT",
                    message=f"Картинка без alt: {img.get('src', '?')}",
                    fix='Додай опис: <img src="..." alt="що на картинці">',
                ))
        return issues


class BrokenLinkChecker(BaseChecker):
    """Перевіряє, чи посилання на сторінці не ведуть у 404/500."""

    name = "broken-links"

    def __init__(self, max_links: int = 30):
        self.max_links = max_links  # ліміт, щоб не чекати вічність

    def check(self, page: Page) -> list[Issue]:
        issues = []
        links = self._collect_links(page)[: self.max_links]
        for link in links:
            status = self._status_of(link)
            if status is None or status >= 400:
                issues.append(Issue(
                    url=page.url,
                    kind="BROKEN_LINK",
                    message=f"Бите посилання ({status or 'недоступне'}): {link}",
                    fix="Виправ адресу посилання або прибери його зі сторінки",
                ))
        return issues

    def _collect_links(self, page: Page) -> list[str]:
        """Збирає всі http(s)-посилання, перетворює відносні на повні."""
        result = []
        for a in self._soup(page).find_all("a", href=True):
            full = urljoin(page.url, a["href"])  # "/about" -> "https://site.com/about"
            if urlparse(full).scheme in ("http", "https") and full not in result:
                result.append(full)
        return result

    def _status_of(self, link: str) -> int | None:
        """Повертає HTTP-код посилання або None, якщо сайт не відповів."""
        try:
            resp = requests.head(link, timeout=5, allow_redirects=True)
            if resp.status_code in (403, 405):  # деякі сайти не люблять HEAD
                resp = requests.get(link, timeout=5)
            return resp.status_code
        except requests.RequestException:
            return None


class SpeedChecker(BaseChecker):
    """Позначає сторінки, які вантажаться повільно."""

    name = "speed"

    def __init__(self, limit_sec: float = 2.0):
        self.limit_sec = limit_sec

    def check(self, page: Page) -> list[Issue]:
        if page.load_time > self.limit_sec:
            return [Issue(
                url=page.url,
                kind="SLOW_PAGE",
                message=f"Сторінка вантажиться {page.load_time:.2f} с "
                        f"(норма до {self.limit_sec} с)",
                fix="Стисни картинки, увімкни кешування, зменш кількість скриптів",
            )]
        return []