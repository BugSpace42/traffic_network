# Traffic Network Constructor API 🚦

Бэкенд для интеллектуального конструктора дорожно-транспортной сети. Позволяет создавать, редактировать и анализировать дорожные сети с поддержкой перекрестков, светофоров и коэффициентов помех.

## Возможности

- **Управление проектами** - создание и редактирование проектов дорожных сетей
- **Работа с узлами** - создание, перемещение, удаление узлов дорожной сети
- **Работа с участками** - создание дорог между узлами с поддержкой кривых линий
- **Полосы движения** - настройка количества полос и их параметров
- **Коэффициенты помех** - добавление ограничений скорости, пешеходных переходов и т.д.
- **Перекрестки** - настройка типов пересечений и разрешенных направлений
- **Светофоры** - конфигурация фаз светофорного регулирования
- **Валидация** - проверка связности графа и конфликтов направлений

## Технологии

- **Python 3.11+**
- **FastAPI** - современный веб-фреймворк
- **SQLite** - легковесная база данных (без необходимости установки PostgreSQL)
- **SQLAlchemy** - ORM для работы с БД
- **Pydantic** - валидация данных
- **NetworkX** - работа с графами
- **Uvicorn** - ASGI сервер

## Требования

- Python 3.11 или выше
- pip (менеджер пакетов Python)
- (Опционально) Git

## Установка и запуск

### 1. Клонирование репозитория

```
git clone https://github.com/your-username/traffic-network-backend.git
cd traffic-network-backend
```

### 2. Создание виртуального окружения

**Windows:**

`python -m venv venv`

`venv\Scripts\activate`

**Linux/Mac:**

`python3 -m venv venv`

`source venv/bin/activate`

### 3. Установка зависимостей

```
pip install --upgrade pip
pip install numpy==1.24.3
pip install shapely==2.0.2
pip install fastapi==0.104.1
pip install uvicorn[standard]==0.24.0
pip install sqlalchemy==2.0.23
pip install pydantic==2.5.0
pip install python-dotenv==1.0.0
pip install networkx==3.2.1
pip install python-multipart==0.0.6
```

### 4. Инициализация базы данных

`python init_simple.py`

### 5. Запуск сервера

`python main.py`

Сервер будет доступен по адресу: http://localhost:8000

## Документация API

После запуска сервера документация доступна по адресам:

Swagger UI: http://localhost:8000/docs

ReDoc: http://localhost:8000/redoc

## Основные endpoints

### Проекты

`GET /api/v1/projects` - список всех проектов

`POST /api/v1/projects` - создать новый проект

`GET /api/v1/projects/{id}` - получить проект по ID

`PUT /api/v1/projects/{id}` - обновить проект

`DELETE /api/v1/projects/{id}` - удалить проект

### Узлы

`GET /api/v1/nodes?project_id={id}` - список узлов проекта

`POST /api/v1/nodes` - создать новый узел

`GET /api/v1/nodes/{id}` - получить узел по ID

`PUT /api/v1/nodes/{id}` - обновить узел

`DELETE /api/v1/nodes/{id}` - удалить узел

### Участки дорог

`GET /api/v1/edges?project_id={id}` - список участков проекта

`POST /api/v1/edges` - создать новый участок

`GET /api/v1/edges/{id}` - получить участок по ID

`PUT /api/v1/edges/{id}` - обновить участок

`DELETE /api/v1/edges/{id}` - удалить участок

`GET /api/v1/edges/{id}/lanes` - получить полосы участка

## Структура проекта

```
traffic_network_backend/
├── app/
│   ├── api/
│   │   └── v1/
│   │       └── endpoints/
│   │           ├── projects.py      # Работа с проектами
│   │           ├── nodes.py          # Работа с узлами
│   │           ├── edges.py          # Работа с участками
│   │           ├── lanes.py          # Работа с полосами
│   │           ├── coefficients.py   # Коэффициенты помех
│   │           ├── intersections.py  # Перекрестки
│   │           └── traffic_lights.py # Светофоры
│   ├── core/
│   │   └── database_sqlite.py        # Подключение к БД
│   ├── models/
│   │   ├── project.py                # Модель проекта
│   │   ├── node.py                    # Модель узла
│   │   ├── edge.py                    # Модель участка
│   │   ├── lane.py                    # Модель полосы
│   │   ├── coefficient.py             # Модель коэффициента
│   │   ├── intersection.py            # Модель перекрестка
│   │   └── traffic_light.py           # Модель светофора
│   ├── schemas/
│   │   ├── project.py                 # Pydantic схемы
│   │   ├── node.py                     # Pydantic схемы
│   │   └── ...                         # Остальные схемы
│   └── services/
│       ├── graph_validator.py         # Валидация графа
│       ├── traffic_validator.py       # Валидация светофоров
│       └── timeline_generator.py      # Генерация временных диаграмм
├── data/                              # Папка с базой данных SQLite
├── main.py                            # Точка входа
├── init_simple.py                      # Инициализация БД
├── requirements.txt                    # Зависимости
└── README.md                           # Этот файл
```

# Тестирование
## Простой тест API
```
import requests

BASE_URL = "http://localhost:8000/api/v1"

# Проверка здоровья
response = requests.get("http://localhost:8000/health")
print(response.json())

# Создание проекта
project = requests.post(f"{BASE_URL}/projects/", json={
    "name": "Тестовый проект",
    "description": "Описание проекта"
}).json()
print(f"Проект создан: {project['id']}")
```

### Запуск всех тестов
`python test_all_api.py`

## Запуск в Docker
### Сборка образа
`docker build -t traffic-network-backend .`

### Запуск контейнера
`docker run -p 8000:8000 -v $(pwd)/data:/app/data traffic-network-backend`

## Возможные проблемы и решения
### 1. Ошибка импорта numpy/shapely
```
pip uninstall numpy shapely -y
pip install numpy==1.24.3
pip install shapely==2.0.2
```
### 2. Порт 8000 уже занят
```
netstat -ano | findstr :8000
taskkill /PID <PID> /F
```
### 3. Ошибка "Table already exists"
```
del data\traffic_network.db
python init_simple.py
```
## Примеры использования
Создание простой дорожной сети

```
import requests 

BASE_URL = "http://localhost:8000/api/v1"

# 1. Создаем проект
project = requests.post(f"{BASE_URL}/projects/", json={
    "name": "Моя дорожная сеть"
}).json()
project_id = project['id']

# 2. Создаем два узла
node1 = requests.post(f"{BASE_URL}/nodes/", json={
    "project_id": project_id,
    "coordinates": {"type": "Point", "coordinates": [37.62, 55.75]}
}).json()

node2 = requests.post(f"{BASE_URL}/nodes/", json={
    "project_id": project_id,
    "coordinates": {"type": "Point", "coordinates": [37.63, 55.76]}
}).json()

# 3. Создаем дорогу между узлами
edge = requests.post(f"{BASE_URL}/edges/", json={
    "project_id": project_id,
    "start_node_id": node1['id'],
    "end_node_id": node2['id'],
    "road_type": "two_way",
    "geometry": {
        "type": "LineString",
        "coordinates": [[37.62, 55.75], [37.63, 55.76]]
    }
}).json()

print("✅ Дорожная сеть создана!")
```
