from collections import Counter
from html import escape

from models import Issue


class Report:
    """Збирає знайдені проблеми і виводить їх у консоль або в HTML."""

    def __init__(self, site: str):
        self.site = site
        self.pages_checked = 0
        self._issues: list[Issue] = []     # _ означає "приховано, ззовні не чіпай"

    def add_page(self) -> None:
        self.pages_checked += 1

    def add(self, issues: list[Issue]) -> None:
        self._issues.extend(issues)

    @property
    def total(self) -> int:
        """Кількість проблем. Читається як поле: report.total (без дужок)."""
        return len(self._issues)

    def print_console(self) -> None:
        print(f"\n=== Звіт для {self.site} ===")
        print(f"Перевірено сторінок: {self.pages_checked}, проблем: {self.total}")
        for kind, count in Counter(i.kind for i in self._issues).most_common():
            print(f"  {kind}: {count}")
        for issue in self._issues:
            print(f"\n[{issue.kind}] {issue.url}")
            print(f"  що не так: {issue.message}")
            print(f"  як виправити: {issue.fix}")

    def save_html(self, path: str) -> None:
        rows = "".join(
            f"<tr><td>{escape(i.kind)}</td><td>{escape(i.url)}</td>"
            f"<td>{escape(i.message)}</td><td>{escape(i.fix)}</td></tr>"
            for i in self._issues
        )
        html = f"""<!DOCTYPE html>
<html lang="uk"><head><meta charset="utf-8"><title>Звіт: {escape(self.site)}</title>
<style>
  body {{ font-family: Arial, sans-serif; margin: 30px; }}
  table {{ border-collapse: collapse; width: 100%; }}
  th, td {{ border: 1px solid #ccc; padding: 8px; text-align: left; vertical-align: top; }}
  th {{ background: #f0f0f0; }}
</style></head><body>
<h1>Звіт перевірки сайту</h1>
<p><b>Сайт:</b> {escape(self.site)}<br>
<b>Сторінок перевірено:</b> {self.pages_checked}<br>
<b>Знайдено проблем:</b> {self.total}</p>
<table><tr><th>Тип</th><th>Сторінка</th><th>Проблема</th><th>Як виправити</th></tr>
{rows}</table></body></html>"""
        with open(path, "w", encoding="utf-8") as f:
            f.write(html)