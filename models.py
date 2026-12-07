from dataclasses import dataclass


@dataclass
class Page:
    """Одна завантажена сторінка сайту."""
    url: str           # адреса сторінки
    status: int        # HTTP-код відповіді (200 = ок, 404 = не знайдено)
    html: str          # текст сторінки
    load_time: float   # скільки секунд вантажилась


@dataclass
class Issue:
    """Одна знайдена проблема + порада, як виправити."""
    url: str        # на якій сторінці
    kind: str       # тип проблеми, напр. "NO_TITLE"
    message: str    # що не так
    fix: str        # як виправити
    