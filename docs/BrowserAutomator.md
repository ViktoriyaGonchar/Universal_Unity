# BrowserAutomator - Документация

## Описание

BrowserAutomator - модуль для автоматического тестирования веб-интерфейсов с генерацией скриншотов и PDF отчетов. Использует Playwright для автоматизации браузера.

## Возможности

- ✅ Навигация по URL
- ✅ Выполнение действий на странице (клики, ввод текста, ожидание)
- ✅ Создание скриншотов
- ✅ Генерация PDF отчетов
- ✅ Настройка размера viewport
- ✅ Обработка ошибок и таймаутов

## API Endpoint

```
POST /api/v1/dev-tools/browser-automator/test
```

## Параметры запроса

```json
{
  "url": "https://example.com",
  "actions": [
    {
      "type": "click",
      "selector": "#button-id"
    },
    {
      "type": "type",
      "selector": "#input-id",
      "text": "Hello World"
    },
    {
      "type": "wait",
      "time": 2000
    }
  ],
  "screenshot": true,
  "pdf_report": false,
  "viewport_width": 1920,
  "viewport_height": 1080,
  "timeout": 30000
}
```

### Параметры

- `url` (обязательный) - URL для тестирования
- `actions` (опционально) - Список действий для выполнения
- `screenshot` (по умолчанию: true) - Создавать ли скриншот
- `pdf_report` (по умолчанию: false) - Генерировать ли PDF отчет
- `viewport_width` (по умолчанию: 1920) - Ширина viewport (320-3840)
- `viewport_height` (по умолчанию: 1080) - Высота viewport (240-2160)
- `timeout` (по умолчанию: 30000) - Таймаут загрузки страницы в миллисекундах (1000-300000)

### Типы действий

1. **click** - Клик по элементу
   ```json
   {
     "type": "click",
     "selector": "#button-id"
   }
   ```

2. **type** - Ввод текста
   ```json
   {
     "type": "type",
     "selector": "#input-id",
     "text": "Text to type"
   }
   ```

3. **wait** - Ожидание (в миллисекундах)
   ```json
   {
     "type": "wait",
     "time": 2000
   }
   ```

4. **wait_for_selector** - Ожидание появления элемента
   ```json
   {
     "type": "wait_for_selector",
     "selector": "#element-id"
   }
   ```

5. **navigate** - Переход на другую страницу
   ```json
   {
     "type": "navigate",
     "url": "https://example.com/page2"
   }
   ```

6. **screenshot** - Создание скриншота в процессе выполнения действий
   ```json
   {
     "type": "screenshot"
   }
   ```

## Пример ответа

```json
{
  "test_id": "test_20241201_120000",
  "url": "https://example.com",
  "timestamp": "20241201_120000",
  "screenshot_path": "uploads/browser_automator/screenshots/test_20241201_120000.png",
  "screenshot_url": "/uploads/browser_automator/screenshots/test_20241201_120000.png",
  "pdf_path": null,
  "pdf_url": null,
  "actions_performed": [
    {
      "action_index": 0,
      "action_type": "click",
      "status": "success",
      "selector": "#button-id"
    }
  ],
  "errors": [],
  "page_title": "Example Domain",
  "page_url": "https://example.com/",
  "status": "success"
}
```

## Примеры использования

### Пример 1: Простой тест со скриншотом

```python
import requests

response = requests.post(
    "http://localhost:8000/api/v1/dev-tools/browser-automator/test",
    json={
        "url": "https://example.com",
        "screenshot": True,
        "pdf_report": False
    }
)

result = response.json()
print(f"Screenshot URL: {result['screenshot_url']}")
```

### Пример 2: Тест с действиями

```python
import requests

response = requests.post(
    "http://localhost:8000/api/v1/dev-tools/browser-automator/test",
    json={
        "url": "https://example.com",
        "actions": [
            {
                "type": "wait",
                "time": 1000
            },
            {
                "type": "click",
                "selector": "a[href='/about']"
            },
            {
                "type": "wait_for_selector",
                "selector": "h1"
            }
        ],
        "screenshot": True,
        "pdf_report": True
    }
)

result = response.json()
print(f"Test ID: {result['test_id']}")
print(f"Screenshot: {result['screenshot_url']}")
print(f"PDF: {result['pdf_url']}")
```

### Пример 3: Тест формы

```python
import requests

response = requests.post(
    "http://localhost:8000/api/v1/dev-tools/browser-automator/test",
    json={
        "url": "https://example.com/form",
        "actions": [
            {
                "type": "type",
                "selector": "#name",
                "text": "John Doe"
            },
            {
                "type": "type",
                "selector": "#email",
                "text": "john@example.com"
            },
            {
                "type": "click",
                "selector": "#submit-button"
            },
            {
                "type": "wait",
                "time": 2000
            },
            {
                "type": "screenshot"
            }
        ],
        "screenshot": True
    }
)
```

## Доступ к файлам

После выполнения теста, скриншоты и PDF файлы доступны по URL:
- Скриншоты: `http://localhost:8000/uploads/browser_automator/screenshots/{test_id}.png`
- PDF: `http://localhost:8000/uploads/browser_automator/pdfs/{test_id}.pdf`

## Обработка ошибок

Модуль обрабатывает следующие типы ошибок:
- Таймаут загрузки страницы
- Ошибки выполнения действий
- Ошибки браузерной автоматизации

Все ошибки возвращаются в поле `errors` ответа.

## Ограничения

- Максимальный timeout: 300 секунд (300000 мс)
- Минимальный timeout: 1 секунда (1000 мс)
- Viewport width: 320-3840 пикселей
- Viewport height: 240-2160 пикселей

## Установка Playwright

Если Playwright не установлен, выполните:

```bash
pip install playwright
playwright install chromium
```

## Примечания

- Браузер запускается в headless режиме по умолчанию
- Все действия выполняются последовательно
- Скриншоты создаются в формате PNG
- PDF отчеты создаются в формате A4

