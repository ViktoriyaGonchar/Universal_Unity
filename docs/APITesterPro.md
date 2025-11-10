# APITester Pro - Документация

## Описание

APITester Pro - легковесный клиент для тестирования REST, GraphQL и WebSocket API с историей запросов и коллекциями. Поддерживает все основные типы API запросов.

## Возможности

- ✅ Тестирование REST API (GET, POST, PUT, DELETE, PATCH)
- ✅ Тестирование GraphQL API
- ✅ Тестирование WebSocket соединений
- ✅ История запросов (до 1000 последних)
- ✅ Сохранение и загрузка коллекций запросов
- ✅ Фильтрация истории по типу API и методу
- ✅ Измерение времени ответа
- ✅ Обработка ошибок и таймаутов

## API Endpoints

### REST API Testing

```
POST /api/v1/dev-tools/api-tester/test/rest
```

**Запрос:**
```json
{
  "method": "GET",
  "url": "https://api.example.com/users",
  "headers": {
    "Authorization": "Bearer token",
    "Content-Type": "application/json"
  },
  "params": {
    "page": 1,
    "limit": 10
  },
  "timeout": 30
}
```

**Ответ:**
```json
{
  "request_id": "rest_20241201_120000_123456",
  "api_type": "REST",
  "method": "GET",
  "url": "https://api.example.com/users",
  "timestamp": "2024-12-01T12:00:00",
  "status_code": 200,
  "response_headers": {
    "content-type": "application/json"
  },
  "response_body": {
    "users": [...]
  },
  "response_time_ms": 245.5,
  "error": null,
  "success": true
}
```

### GraphQL API Testing

```
POST /api/v1/dev-tools/api-tester/test/graphql
```

**Запрос:**
```json
{
  "url": "https://api.example.com/graphql",
  "query": "query GetUser($id: ID!) { user(id: $id) { name email } }",
  "variables": {
    "id": "123"
  },
  "headers": {
    "Authorization": "Bearer token"
  },
  "timeout": 30
}
```

**Ответ:**
```json
{
  "request_id": "graphql_20241201_120000_123456",
  "api_type": "GraphQL",
  "url": "https://api.example.com/graphql",
  "query": "query GetUser($id: ID!) { user(id: $id) { name email } }",
  "variables": {
    "id": "123"
  },
  "timestamp": "2024-12-01T12:00:00",
  "response_data": {
    "user": {
      "name": "John Doe",
      "email": "john@example.com"
    }
  },
  "response_errors": null,
  "response_time_ms": 180.2,
  "error": null,
  "success": true
}
```

### WebSocket API Testing

```
POST /api/v1/dev-tools/api-tester/test/websocket
```

**Запрос:**
```json
{
  "url": "wss://api.example.com/ws",
  "message": "{\"type\": \"ping\", \"data\": \"hello\"}",
  "headers": {
    "Authorization": "Bearer token"
  },
  "timeout": 30,
  "wait_for_response": true
}
```

**Ответ:**
```json
{
  "request_id": "ws_20241201_120000_123456",
  "api_type": "WebSocket",
  "url": "wss://api.example.com/ws",
  "message": "{\"type\": \"ping\", \"data\": \"hello\"}",
  "timestamp": "2024-12-01T12:00:00",
  "response": "{\"type\": \"pong\", \"data\": \"hello\"}",
  "response_time_ms": 15.3,
  "error": null,
  "success": true
}
```

### Generic API Testing (Backward Compatibility)

```
POST /api/v1/dev-tools/api-tester/test
```

Автоматически определяет тип API на основе `api_type`:
- `REST` - для REST API
- `GraphQL` - для GraphQL (требует `query` в body)
- `WebSocket` - для WebSocket (требует `message` в body)

### История запросов

```
GET /api/v1/dev-tools/api-tester/history?limit=50&api_type=REST&method=GET
```

**Параметры:**
- `limit` (по умолчанию: 50) - максимальное количество запросов (1-1000)
- `api_type` (опционально) - фильтр по типу: REST, GraphQL, WebSocket
- `method` (опционально) - фильтр по HTTP методу (только для REST)

**Ответ:**
```json
{
  "status": "success",
  "count": 25,
  "history": [
    {
      "request_id": "rest_20241201_120000_123456",
      "api_type": "REST",
      "method": "GET",
      "url": "https://api.example.com/users",
      "timestamp": "2024-12-01T12:00:00",
      "status_code": 200,
      "response_time_ms": 245.5,
      "success": true
    },
    ...
  ]
}
```

### Коллекции

#### Сохранение коллекции

```
POST /api/v1/dev-tools/api-tester/collections
```

**Запрос:**
```json
{
  "name": "user_api_tests",
  "requests": [
    {
      "method": "GET",
      "url": "https://api.example.com/users",
      "headers": {"Authorization": "Bearer token"}
    },
    {
      "method": "POST",
      "url": "https://api.example.com/users",
      "body": {"name": "John", "email": "john@example.com"}
    }
  ]
}
```

#### Список коллекций

```
GET /api/v1/dev-tools/api-tester/collections
```

**Ответ:**
```json
{
  "status": "success",
  "collections": ["user_api_tests", "product_api_tests"],
  "count": 2
}
```

#### Загрузка коллекции

```
GET /api/v1/dev-tools/api-tester/collections/{name}
```

**Ответ:**
```json
{
  "status": "success",
  "collection": {
    "name": "user_api_tests",
    "created_at": "2024-12-01T12:00:00",
    "requests": [...]
  }
}
```

## Примеры использования

### Пример 1: Простой GET запрос

```python
import requests

response = requests.post(
    "http://localhost:8000/api/v1/dev-tools/api-tester/test/rest",
    json={
        "method": "GET",
        "url": "https://jsonplaceholder.typicode.com/posts/1"
    }
)

result = response.json()
print(f"Status: {result['status_code']}")
print(f"Response time: {result['response_time_ms']}ms")
print(f"Body: {result['response_body']}")
```

### Пример 2: POST запрос с телом

```python
import requests

response = requests.post(
    "http://localhost:8000/api/v1/dev-tools/api-tester/test/rest",
    json={
        "method": "POST",
        "url": "https://jsonplaceholder.typicode.com/posts",
        "headers": {
            "Content-Type": "application/json"
        },
        "body": {
            "title": "Test Post",
            "body": "This is a test post",
            "userId": 1
        }
    }
)

result = response.json()
print(f"Created post ID: {result['response_body']['id']}")
```

### Пример 3: GraphQL запрос

```python
import requests

response = requests.post(
    "http://localhost:8000/api/v1/dev-tools/api-tester/test/graphql",
    json={
        "url": "https://api.github.com/graphql",
        "query": """
            query {
                viewer {
                    login
                    name
                }
            }
        """,
        "headers": {
            "Authorization": "Bearer YOUR_TOKEN"
        }
    }
)

result = response.json()
print(f"User: {result['response_data']['viewer']['login']}")
```

### Пример 4: WebSocket тест

```python
import requests

response = requests.post(
    "http://localhost:8000/api/v1/dev-tools/api-tester/test/websocket",
    json={
        "url": "wss://echo.websocket.org",
        "message": "Hello, WebSocket!",
        "wait_for_response": True
    }
)

result = response.json()
print(f"Response: {result['response']}")
```

### Пример 5: Сохранение коллекции

```python
import requests

collection = {
    "name": "my_api_tests",
    "requests": [
        {
            "method": "GET",
            "url": "https://api.example.com/users",
            "headers": {"Authorization": "Bearer token"}
        },
        {
            "method": "POST",
            "url": "https://api.example.com/users",
            "body": {"name": "John", "email": "john@example.com"}
        }
    ]
}

response = requests.post(
    "http://localhost:8000/api/v1/dev-tools/api-tester/collections",
    json=collection
)

print(response.json())
```

### Пример 6: Получение истории

```python
import requests

# Получить последние 100 REST запросов
response = requests.get(
    "http://localhost:8000/api/v1/dev-tools/api-tester/history",
    params={
        "limit": 100,
        "api_type": "REST",
        "method": "GET"
    }
)

history = response.json()
print(f"Total requests: {history['count']}")
for request in history['history']:
    print(f"{request['method']} {request['url']} - {request['status_code']}")
```

## Особенности

### REST API

- Поддержка всех HTTP методов: GET, POST, PUT, DELETE, PATCH
- Автоматическое определение Content-Type для JSON
- Поддержка query параметров
- Обработка таймаутов
- Измерение времени ответа

### GraphQL

- Выполнение GraphQL запросов
- Поддержка переменных (variables)
- Обработка ошибок GraphQL
- Кастомные заголовки

### WebSocket

- Подключение к WebSocket серверам
- Отправка сообщений
- Получение ответов (опционально)
- Обработка таймаутов

### История

- Автоматическое сохранение всех запросов
- Хранение до 1000 последних запросов
- Фильтрация по типу API и методу
- Быстрый доступ к истории

### Коллекции

- Сохранение наборов запросов
- Загрузка сохраненных коллекций
- Удобное управление тестовыми сценариями

## Ограничения

- Максимальный timeout: 300 секунд
- Минимальный timeout: 1 секунда
- История: до 1000 последних запросов
- WebSocket: поддерживается только отправка одного сообщения и получение одного ответа

## Установка зависимостей

Все необходимые зависимости уже включены в `requirements.txt`:
- `httpx` - для REST API
- `gql` - для GraphQL
- `websockets` - для WebSocket

## Примечания

- Все запросы автоматически сохраняются в историю
- История хранится в файле `uploads/api_tester/history.json`
- Коллекции хранятся в `uploads/api_tester/collections/`
- Для WebSocket используется библиотека `websockets`
- Для GraphQL используется библиотека `gql`

