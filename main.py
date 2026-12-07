import time
import requests

from models import Page
from checkers import TitleChecker, ImageAltChecker, BrokenLinkChecker, SpeedChecker


def fetch(url: str) -> Page:
    """Завантажує сторінку і загортає результат в об'єкт Page."""
    start = time.time()
    resp = requests.get(url, timeout=10, headers={"User-Agent": "SiteChecker/0.1"})
    return Page(url=url, status=resp.status_code,
                html=resp.text, load_time=time.time() - start)


if __name__ == "__main__":
    page = fetch("http://localhost:8000/demo/bad.html")
    print(f"Завантажено {page.url}: статус {page.status}, {page.load_time:.2f} с")

    # список різних checker'ів — але працюємо з ними однаково
    checkers = [TitleChecker(), ImageAltChecker(), BrokenLinkChecker(), SpeedChecker()]

    for checker in checkers:
        issues = checker.check(page)          # <-- поліморфізм тут
        print(f"[{checker.name}] знайдено проблем: {len(issues)}")
        for issue in issues:
            print("   -", issue.message)
            print("     як виправити:", issue.fix)