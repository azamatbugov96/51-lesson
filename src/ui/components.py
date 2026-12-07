# Импорт необходимых библиотек и модулей
import flet as ft                  # Фреймворк для создания пользовательского интерфейса
from ui.styles import AppStyles    # Импорт стилей приложения (будет рассмотрен в следующей части урока)
import asyncio                     # Библиотека для асинхронного программирования
import random                      # Модуль для генерации случайных чисел (используется для создания случайного 4-значного PIN-кода)
# Импорт функций для управления учетными данными (сохранение, загрузка, верификация PIN и сброс)
from utils.crypto_storage import save_credentials, load_credentials, verify_pin, clear_credentials
# Импорт функции для валидации API-ключа OpenRouter и проверки баланса аккаунта
from utils.openrouter_api import verify_openrouter_key


class AuthWindow(ft.UserControl):
    def __init__(self, on_auth_success):
        super().__init__()
        self.on_auth_success = on_auth_success  # Функция, которая запускает основное приложение

    def build(self):
        self.creds = load_credentials()
        self.is_first_time = "api_key" not in self.creds

        # Контейнер для отображения статуса/ошибок
        self.status_text = ft.Text(value="", color=ft.colors.RED_400, weight=ft.FontWeight.BOLD)
        
        if self.is_first_time:
            return self.build_first_time_view()
        else:
            return self.build_pin_view()

    def build_first_time_view(self):
        """Окно ввода API ключа при первом входе."""
        self.key_input = ft.TextField(
            label="Введите API-ключ OpenRouter",
            password=True,
            can_reveal_password=True,
            width=400,
            border_color=ft.colors.BLUE_400
        )
        
        return ft.Container(
            content=ft.Column([
                ft.Text("Первый запуск: Настройка ключа", size=24, weight=ft.FontWeight.BOLD),
                ft.Text("Пожалуйста, введите ваш API-ключ от OpenRouter.ai для авторизации.", size=14, color=ft.colors.GREY_400),
                self.key_input,
                self.status_text,
                ft.ElevatedButton(
                    text="Проверить и активировать",
                    on_click=self.handle_key_activation,
                    style=ft.ButtonStyle(color=ft.colors.WHITE, bgcolor=ft.colors.BLUE_600)
                )
            ], alignment=ft.MainAxisAlignment.CENTER, horizontal_alignment=ft.CrossAxisAlignment.CENTER, spacing=20),
            alignment=ft.alignment.center,
            padding=40
        )

    def build_pin_view(self):
        """Окно ввода PIN при повторных входах."""
        self.pin_input = ft.TextField(
            label="Введите 4-значный PIN-код",
            password=True,
            can_reveal_password=True,
            keyboard_type=ft.KeyboardType.NUMBER,
            max_length=4,
            width=200,
            text_align=ft.TextAlign.CENTER,
            border_color=ft.colors.BLUE_400
        )
        
        return ft.Container(
            content=ft.Column([
                ft.Icon(name=ft.icons.LOCK_PERSON_OUTLINED, size=60, color=ft.colors.BLUE_400),
                ft.Text("Авторизация в приложении", size=22, weight=ft.FontWeight.BOLD),
                self.pin_input,
                self.status_text,
                ft.Row([
                    ft.ElevatedButton(
                        text="Войти",
                        on_click=self.handle_pin_login,
                        style=ft.ButtonStyle(color=ft.colors.WHITE, bgcolor=ft.colors.GREEN_600)
                    ),
                    ft.TextButton(
                        text="Сбросить ключ",
                        icon=ft.icons.REFRESH,
                        on_click=self.handle_reset,
                        style=ft.ButtonStyle(color=ft.colors.RED_400)
                    )
                ], alignment=ft.MainAxisAlignment.CENTER, spacing=15)
            ], alignment=ft.MainAxisAlignment.CENTER, horizontal_alignment=ft.CrossAxisAlignment.CENTER, spacing=20),
            alignment=ft.alignment.center,
            padding=40
        )

    def handle_key_activation(self, e):
        api_key = self.key_input.value.strip()
        if not api_key:
            self.status_text.value = "Поле ключа не может быть пустым!"
            self.update()
            return
        
        self.status_text.value = "Проверка ключа..."
        self.status_text.color = ft.colors.BLUE_200
        self.update()
        
        is_valid, msg = verify_openrouter_key(api_key)
        if is_valid:
            # Генерируем 4-значный случайный PIN
            generated_pin = f"{random.randint(1000, 9999)}"
            # Сохраняем связку в БД / кеш
            save_credentials(api_key, generated_pin)
            
            # Показываем диалоговое окно с PIN-кодом
            def close_dialog(e):
                self.page.dialog.open = False
                self.page.update()
                self.on_auth_success() # Запускаем основное приложение

            self.page.dialog = ft.AlertDialog(
                title=ft.Text("Успешная авторизация!", weight=ft.FontWeight.BOLD),
                content=ft.Column([
                    ft.Text("Ваш аккаунт успешно привязан. Запомните или запишите ваш сгенерированный PIN-код:"),
                    ft.Container(
                        # Удален несовместимый параметр letter_spacing
                        content=ft.Text(generated_pin, size=32, weight=ft.FontWeight.BOLD),
                        bgcolor=ft.colors.BLUE_900,
                        padding=15,
                        border_radius=10,
                        alignment=ft.alignment.center
                    ),
                    ft.Text("Этот PIN понадобится при следующем запуске приложения.", size=12, color=ft.colors.GREY_400)
                ], tight=True, spacing=15),
                actions=[
                    ft.TextButton("Понятно, открыть приложение", on_click=close_dialog)
                ],
                modal=True
            )
            self.page.dialog.open = True
            self.page.update()
        else:
            self.status_text.value = f"Ошибка: {msg}"
            self.status_text.color = ft.colors.RED_400
            self.update()

    def handle_pin_login(self, e):
        entered_pin = self.pin_input.value.strip()
        if verify_pin(entered_pin):
            self.on_auth_success()
        else:
            self.status_text.value = "Неверный PIN-код! Попробуйте снова."
            self.status_text.color = ft.colors.RED_400
            self.pin_input.value = ""
            self.update()

    def handle_reset(self, e):
        # Очищаем данные
        clear_credentials()
        # Перерисовываем на вид первого входа
        self.creds = {}
        self.is_first_time = True
        self.status_text.value = "Данные сброшены. Введите новый ключ."
        self.status_text.color = ft.colors.GREEN_400
        
        # Обновляем контент страницы авторизации
        self.controls = [self.build_first_time_view()]
        self.update()

class MessageBubble(ft.Container):
    """
    Компонент "пузырька" сообщения в чате.
    
    Наследуется от ft.Container для создания стилизованного контейнера сообщения.
    Отображает сообщения пользователя и AI с разными стилями и позиционированием.
    
    Args:
        message (str): Текст сообщения для отображения
        is_user (bool): Флаг, указывающий, является ли это сообщением пользователя
    """
    def __init__(self, message: str, is_user: bool):
        # Инициализация родительского класса Container
        super().__init__()
        
        # Настройка отступов внутри пузырька
        self.padding = 10
        
        # Настройка скругления углов пузырька
        self.border_radius = 10
        
        # Установка цвета фона в зависимости от отправителя:
        # - Синий для сообщений пользователя
        # - Серый для сообщений AI
        self.bgcolor = ft.Colors.BLUE_700 if is_user else ft.Colors.GREY_700
        
        # Установка выравнивания пузырька:
        # - Справа для сообщений пользователя
        # - Слева для сообщений AI
        self.alignment = ft.alignment.center_right if is_user else ft.alignment.center_left
        
        # Настройка внешних отступов для создания эффекта диалога:
        # - Отступ слева для сообщений пользователя
        # - Отступ справа для сообщений AI
        # - Небольшие отступы сверху и снизу для разделения сообщений
        self.margin = ft.margin.only(
            left=50 if is_user else 0,      # Отступ слева
            right=0 if is_user else 50,      # Отступ справа
            top=5,                           # Отступ сверху
            bottom=5                         # Отступ снизу
        )
        
        # Создание содержимого пузырька
        self.content = ft.Column(
            controls=[
                # Текст сообщения с настройками отображения
                ft.Text(
                    value=message,                    # Текст сообщения
                    color=ft.Colors.WHITE,            # Белый цвет текста
                    size=16,                         # Размер шрифта
                    selectable=True,                 # Возможность выделения текста
                    weight=ft.FontWeight.W_400       # Нормальная толщина шрифта
                )
            ],
            tight=True  # Плотное расположение элементов в колонке
        )


class ModelSelector(ft.Dropdown):
    """
    Выпадающий список для выбора AI модели с функцией поиска.
    
    Наследуется от ft.Dropdown для создания кастомного выпадающего списка
    с дополнительным полем поиска для фильтрации моделей.
    
    Args:
        models (list): Список доступных моделей в формате:
                      [{"id": "model-id", "name": "Model Name"}, ...]
    """
    def __init__(self, models: list):
        # Инициализация родительского класса Dropdown
        super().__init__()
        
        # Применение стилей из конфигурации к компоненту
        for key, value in AppStyles.MODEL_DROPDOWN.items():
            setattr(self, key, value)
            
        # Настройка внешнего вида выпадающего списка
        self.label = None                    # Убираем текстовую метку
        self.hint_text = "Выбор модели"      # Текст-подсказка
        
        # Создание списка опций из предоставленных моделей
        self.options = [
            ft.dropdown.Option(
                key=model['id'],             # ID модели как ключ
                text=model['name']           # Название модели как отображаемый текст
            ) for model in models
        ]
        
        # Сохранение полного списка опций для фильтрации
        self.all_options = self.options.copy()
        
        # Установка начального значения (первая модель из списка)
        self.value = models[0]['id'] if models else None
        
        # Создание поля поиска для фильтрации моделей
        self.search_field = ft.TextField(
            on_change=self.filter_options,        # Функция обработки изменений
            hint_text="Поиск модели",            # Текст-подсказка в поле поиска
            **AppStyles.MODEL_SEARCH_FIELD       # Применение стилей из конфигурации
        )

    def filter_options(self, e):
        """
        Фильтрация списка моделей на основе введенного текста поиска.
        
        Args:
            e: Событие изменения текста в поле поиска
        """
        # Получение текста поиска в нижнем регистре
        search_text = self.search_field.value.lower() if self.search_field.value else ""
        
        # Если поле поиска пустое - показываем все модели
        if not search_text:
            self.options = self.all_options
        else:
            # Фильтрация моделей по тексту поиска
            # Ищем совпадения в названии или ID модели
            self.options = [
                opt for opt in self.all_options
                if search_text in opt.text.lower() or search_text in opt.key.lower()
            ]
        
        # Обновление интерфейса для отображения отфильтрованного списка
        e.page.update()