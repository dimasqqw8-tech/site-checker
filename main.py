import sys

from crawler import Crawler
from checkers import TitleChecker, ImageAltChecker, BrokenLinkChecker, SpeedChecker
from report import Report


if __name__ == "__main__":
    url = sys.argv[1] if len(sys.argv) > 1 else "http://localhost:8000/demo/bad.html"

    checkers = [TitleChecker(), ImageAltChecker(), BrokenLinkChecker(), SpeedChecker()]
    report = Report(url)

    for page in Crawler(url, max_pages=10).crawl():
        report.add_page()
        for checker in checkers:
            report.add(checker.check(page))      # поліморфізм

    report.print_console()
    report.save_html("report.html")
    print("\nHTML-звіт збережено: report.html")