# Импорт необходимых библиотек и модулей
import json                        # Библиотека для работы с JSON-данными
import os                          # Библиотека для работы с операционной системой
import hashlib                     # Библиотека для шифрования ключа

DB_PATH = os.path.join(os.path.expanduser("~"), ".aichat_auth.json")

def hash_pin(pin: str) -> str:
    """Хеширует PIN-код для безопасного хранения."""
    return hashlib.sha256(pin.encode()).hexdigest()

def save_credentials(api_key: str, pin: str):
    """Сохраняет захешированный PIN и API-ключ."""
    data = {
        "api_key": api_key, 
        "pin_hash": hash_pin(pin)
    }
    with open(DB_PATH, "w", encoding="utf-8") as f:
        json.dump(data, f)

def load_credentials() -> dict:
    """Загружает учетные данные, если они существуют."""
    if not os.path.exists(DB_PATH):
        return {}
    try:
        with open(DB_PATH, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return {}

def verify_pin(input_pin: str) -> bool:
    """Проверяет введенный PIN на соответствие сохраненному хешу."""
    creds = load_credentials()
    if not creds:
        return False
    return creds.get("pin_hash") == hash_pin(input_pin)

def clear_credentials():
    """Удаляет сохраненный ключ и PIN (для сброса)."""
    if os.path.exists(DB_PATH):
        try:
            os.remove(DB_PATH)
        except Exception:
            pass