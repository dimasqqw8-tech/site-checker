from abc import ABC, abstractmethod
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