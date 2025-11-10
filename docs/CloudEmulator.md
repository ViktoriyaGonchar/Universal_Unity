# CloudEmulator - Документация

## Описание

CloudEmulator - локальный эмулятор облачных сервисов AWS для разработки и тестирования без интернета. Использует библиотеку `moto` для эмуляции AWS сервисов.

## Возможности

- ✅ Эмуляция AWS S3 (бакеты, загрузка файлов)
- ✅ Эмуляция AWS Lambda (создание и вызов функций)
- ✅ Эмуляция AWS DynamoDB (таблицы)
- ✅ Эмуляция AWS SQS (очереди, сообщения)
- ✅ Эмуляция AWS SNS (топики)
- ✅ Сохранение состояния между запросами
- ✅ Работа без интернета

## Поддерживаемые сервисы

1. **S3** - Object Storage
2. **Lambda** - Serverless Functions
3. **DynamoDB** - NoSQL Database
4. **SQS** - Message Queue
5. **SNS** - Notification Service

## API Endpoints

### Универсальный endpoint

```
POST /api/v1/dev-tools/cloud-emulator/execute
```

**Запрос:**
```json
{
  "service": "S3",
  "action": "create_bucket",
  "params": {
    "bucket_name": "my-bucket",
    "region": "us-east-1"
  }
}
```

**Ответ:**
```json
{
  "success": true,
  "message": "Bucket 'my-bucket' created successfully",
  "data": {
    "bucket_name": "my-bucket",
    "region": "us-east-1"
  }
}
```

### Получение списка сервисов

```
GET /api/v1/dev-tools/cloud-emulator/services
```

**Ответ:**
```json
{
  "status": "success",
  "services": ["S3", "Lambda", "DynamoDB", "SQS", "SNS"],
  "count": 5
}
```

### Получение действий для сервиса

```
GET /api/v1/dev-tools/cloud-emulator/services/{service}/actions
```

**Пример:**
```
GET /api/v1/dev-tools/cloud-emulator/services/S3/actions
```

**Ответ:**
```json
{
  "status": "success",
  "service": "S3",
  "actions": ["create_bucket", "list_buckets", "upload_file", "list_objects"],
  "count": 4
}
```

## S3 Operations

### Создание бакета

```
POST /api/v1/dev-tools/cloud-emulator/s3/buckets
```

**Запрос:**
```json
{
  "bucket_name": "my-test-bucket",
  "region": "us-east-1"
}
```

### Список бакетов

```
GET /api/v1/dev-tools/cloud-emulator/s3/buckets
```

### Загрузка файла

```
POST /api/v1/dev-tools/cloud-emulator/s3/upload
```

**Запрос:**
```json
{
  "bucket_name": "my-test-bucket",
  "key": "folder/file.txt",
  "content": "Hello, World!",
  "content_type": "text/plain"
}
```

### Список объектов

**Через универсальный endpoint:**
```json
{
  "service": "S3",
  "action": "list_objects",
  "params": {
    "bucket_name": "my-test-bucket",
    "prefix": "folder/"
  }
}
```

## Lambda Operations

### Создание функции

```
POST /api/v1/dev-tools/cloud-emulator/lambda/functions
```

**Запрос:**
```json
{
  "function_name": "my-function",
  "runtime": "python3.9",
  "handler": "lambda_function.handler",
  "code": "def handler(event, context):\n    return {'statusCode': 200, 'body': 'Hello from Lambda!'}",
  "role": "arn:aws:iam::123456789012:role/lambda-role"
}
```

### Список функций

```
GET /api/v1/dev-tools/cloud-emulator/lambda/functions
```

### Вызов функции

```
POST /api/v1/dev-tools/cloud-emulator/lambda/invoke
```

**Запрос:**
```json
{
  "function_name": "my-function",
  "payload": {
    "key": "value"
  }
}
```

## DynamoDB Operations

### Создание таблицы

**Через универсальный endpoint:**
```json
{
  "service": "DynamoDB",
  "action": "create_table",
  "params": {
    "table_name": "users",
    "key_schema": [
      {
        "AttributeName": "id",
        "KeyType": "HASH"
      }
    ],
    "attribute_definitions": [
      {
        "AttributeName": "id",
        "AttributeType": "S"
      }
    ]
  }
}
```

### Список таблиц

**Через универсальный endpoint:**
```json
{
  "service": "DynamoDB",
  "action": "list_tables"
}
```

## SQS Operations

### Создание очереди

**Через универсальный endpoint:**
```json
{
  "service": "SQS",
  "action": "create_queue",
  "params": {
    "queue_name": "my-queue"
  }
}
```

### Список очередей

**Через универсальный endpoint:**
```json
{
  "service": "SQS",
  "action": "list_queues"
}
```

### Отправка сообщения

**Через универсальный endpoint:**
```json
{
  "service": "SQS",
  "action": "send_message",
  "params": {
    "queue_url": "https://sqs.us-east-1.amazonaws.com/123456789012/my-queue",
    "message_body": "Hello, SQS!",
    "attributes": {
      "CustomAttribute": "value"
    }
  }
}
```

## SNS Operations

### Создание топика

**Через универсальный endpoint:**
```json
{
  "service": "SNS",
  "action": "create_topic",
  "params": {
    "topic_name": "my-topic"
  }
}
```

### Список топиков

**Через универсальный endpoint:**
```json
{
  "service": "SNS",
  "action": "list_topics"
}
```

## Примеры использования

### Пример 1: Работа с S3

```python
import requests

# Создать бакет
response = requests.post(
    "http://localhost:8000/api/v1/dev-tools/cloud-emulator/s3/buckets",
    json={
        "bucket_name": "my-bucket",
        "region": "us-east-1"
    }
)
print(response.json())

# Загрузить файл
response = requests.post(
    "http://localhost:8000/api/v1/dev-tools/cloud-emulator/s3/upload",
    json={
        "bucket_name": "my-bucket",
        "key": "test.txt",
        "content": "Hello, S3!",
        "content_type": "text/plain"
    }
)
print(response.json())

# Список объектов
response = requests.post(
    "http://localhost:8000/api/v1/dev-tools/cloud-emulator/execute",
    json={
        "service": "S3",
        "action": "list_objects",
        "params": {
            "bucket_name": "my-bucket"
        }
    }
)
print(response.json())
```

### Пример 2: Работа с Lambda

```python
import requests

# Создать функцию
lambda_code = """
def handler(event, context):
    name = event.get('name', 'World')
    return {
        'statusCode': 200,
        'body': f'Hello, {name}!'
    }
"""

response = requests.post(
    "http://localhost:8000/api/v1/dev-tools/cloud-emulator/lambda/functions",
    json={
        "function_name": "hello-world",
        "runtime": "python3.9",
        "handler": "lambda_function.handler",
        "code": lambda_code
    }
)
print(response.json())

# Вызвать функцию
response = requests.post(
    "http://localhost:8000/api/v1/dev-tools/cloud-emulator/lambda/invoke",
    json={
        "function_name": "hello-world",
        "payload": {
            "name": "CloudEmulator"
        }
    }
)
print(response.json())
```

### Пример 3: Работа с SQS

```python
import requests

# Создать очередь
response = requests.post(
    "http://localhost:8000/api/v1/dev-tools/cloud-emulator/execute",
    json={
        "service": "SQS",
        "action": "create_queue",
        "params": {
            "queue_name": "my-queue"
        }
    }
)
result = response.json()
queue_url = result['data']['queue_url']

# Отправить сообщение
response = requests.post(
    "http://localhost:8000/api/v1/dev-tools/cloud-emulator/execute",
    json={
        "service": "SQS",
        "action": "send_message",
        "params": {
            "queue_url": queue_url,
            "message_body": "Test message"
        }
    }
)
print(response.json())
```

## Особенности

### Сохранение состояния

CloudEmulator сохраняет состояние между запросами в файл `uploads/cloud_emulator/state.json`. Это позволяет:
- Сохранять созданные ресурсы между перезапусками
- Отслеживать историю операций
- Восстанавливать состояние при необходимости

### Эмуляция vs Реальный AWS

- **Эмуляция**: Работает локально, не требует интернета, бесплатно
- **Ограничения**: Не все функции AWS полностью эмулированы
- **Использование**: Идеально для разработки и тестирования

### Поддерживаемые runtime для Lambda

- `python3.9`
- `python3.10`
- `python3.11`
- `nodejs18.x`
- И другие (зависит от moto)

## Ограничения

- Эмуляция не покрывает все функции реальных AWS сервисов
- Некоторые продвинутые функции могут не работать
- Состояние хранится локально и не синхронизируется с AWS
- Lambda функции выполняются в упрощенном режиме

## Установка зависимостей

Все необходимые зависимости уже включены в `requirements.txt`:
- `boto3` - AWS SDK для Python
- `moto` - Библиотека для эмуляции AWS сервисов

## Примечания

- Все операции выполняются локально
- Не требуется реальный AWS аккаунт
- Идеально для разработки и тестирования
- Состояние сохраняется между запросами
- Можно использовать для обучения AWS сервисам

## Дополнительные ресурсы

- [Moto Documentation](https://docs.getmoto.org/)
- [Boto3 Documentation](https://boto3.amazonaws.com/v1/documentation/api/latest/index.html)
- [AWS Service Documentation](https://docs.aws.amazon.com/)

