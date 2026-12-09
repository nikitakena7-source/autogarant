import hmac
import hashlib
from urllib.parse import unquote
from ..config import settings

def validate_telegram_init_data(init_data: str) -> bool:
    """
    Валидация данных initData, полученных от Telegram Web App.
    """
    try:
        data_dict = dict(item.split("=") for item in init_data.split("&"))
        hash_received = data_dict.pop("hash")

        # Сортировка по ключам для создания data_check_string
        data_check_string = "\n".join(f"{k}={v}" for k, v in sorted(data_dict.items()))

        # Вычисление HMAC-SHA256
        secret_key = hmac.new(
            "WebAppData".encode(), settings.BOT_TOKEN.encode(), hashlib.sha256
        ).digest()

        computed_hash = hmac.new(
            secret_key, data_check_string.encode(), hashlib.sha256
        ).hexdigest()

        return hmac.compare_digest(computed_hash, hash_received)
    except Exception:
        return False
