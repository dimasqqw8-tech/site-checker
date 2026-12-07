# Site Health Checker

Консольна програма на Python, яка обходить сайт і знаходить типові проблеми
(биті посилання, відсутні `<title>`, картинки без `alt`, повільні сторінки).
Для кожної проблеми програма дає пораду, як її виправити.
Результат виводиться в консоль і зберігається в `report.html`.

## Встановлення

```
python -m venv .venv
.venv\Scripts\activate
pip install requests beautifulsoup4
```

## Запуск

```
python main.py https://example.com
```

Без аргументу перевіряється демо-сторінка `demo/bad.html`
(спершу запусти `python -m http.server 8000`).

## Структура проєкту

| Файл | Клас | Роль |
|---|---|---|
| `models.py` | `Page`, `Issue` | дані: сторінка і знайдена проблема |
| `checkers.py` | `BaseChecker` та нащадки | перевірки |
| `crawler.py` | `Crawler` | обхід сайту в межах одного домену |
| `report.py` | `Report` | збір і виведення результатів |
| `main.py` | — | точка входу |

## ООП-принципи в проєкті

- **Abstraction (абстракція):** `BaseChecker` — абстрактний клас з методом `check()`.
- **Inheritance (наслідування):** `TitleChecker`, `ImageAltChecker`, `BrokenLinkChecker`,
  `SpeedChecker` успадковують `BaseChecker`.
- **Polymorphism (поліморфізм):** `main.py` викликає `checker.check(page)`
  для різних класів однаково.
- **Encapsulation (інкапсуляція):** `Report` приховує список `_issues`
  і надає методи `add()`, `total`, `print_console()`.

## Як додати нову перевірку

1. Створи клас-нащадок `BaseChecker` у `checkers.py` і реалізуй `check(page)`.
2. Додай його в список `checkers` у `main.py`.

Інші файли змінювати не потрібно (принцип Open/Closed).