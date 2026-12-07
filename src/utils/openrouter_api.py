# Импорт необходимых библиотек и модулей
import requests  # Библиотека для отправки HTTP-запросов (используется для проверки API-ключа и баланса на OpenRouter)

def verify_openrouter_key(api_key: str) -> tuple[bool, str]:
    """
    Проверяет валидность ключа OpenRouter и баланс.
    Возвращает (is_valid, error_or_success_message).
    """
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json"
    }
    try:
        # Эндпоинт OpenRouter для проверки лимитов и баланса текущего ключа
        response = requests.get("https://openrouter.ai/api/v1/auth/key", headers=headers, timeout=10)
        if response.status_code == 200:
            data = response.json()
            # Проверяем баланс или лимиты (в зависимости от структуры ответа)
            # Обычно возвращается объект с полем "data" -> "limit" и "usage"
            # Для полностью бесплатного или предоплаченного ключа смотрим доступность
            key_data = data.get("data", {})
            limit = key_data.get("limit", 0)
            usage = key_data.get("usage", 0)
            
            # Если лимит равен null/None, это может означать безлимитный или постоплатный аккаунт
            if limit is None:
                return True, "Ключ валиден (безлимитный)"
                
            balance = limit - usage
            if balance > 0 or limit == 0: 
                # Если limit == 0 и usage == 0, это может быть новый аккаунт с промо-балансом или без ограничений
                return True, f"Ключ валиден. Доступный лимит: {balance:.4f} USD"
            else:
                return False, "Недостаточно средств на балансе OpenRouter!"
        else:
            return False, "Неверный API-ключ или ошибка сервера (401/403)"
    except Exception as e:
        return False, f"Ошибка сети: {str(e)}"