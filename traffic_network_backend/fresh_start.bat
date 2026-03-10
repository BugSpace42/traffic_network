@echo off
chcp 65001 >nul
echo ========================================
echo   ПОЛНОСТЬЮ НОВОЕ НАЧАЛО
echo ========================================
echo.

echo 1. Создаем виртуальное окружение...
python -m venv venv

echo 2. Активируем виртуальное окружение...
call venv\Scripts\activate.bat

echo 3. Обновляем pip и устанавливаем базовые пакеты...
python -m pip install --upgrade pip
pip install setuptools wheel

echo 4. Устанавливаем все зависимости...
pip install numpy==1.24.3
pip install shapely==2.0.2
pip install fastapi==0.104.1
pip install uvicorn[standard]==0.24.0
pip install sqlalchemy==2.0.23
pip install pydantic==2.5.0
pip install python-dotenv==1.0.0
pip install networkx==3.2.1
pip install python-multipart==0.0.6

echo 5. Проверяем установку...
python -c "import numpy; print(f'✅ NumPy {numpy.__version__}')"
python -c "import shapely; print('✅ Shapely')"
python -c "import fastapi; print('✅ FastAPI')"

echo.
echo 6. Инициализируем базу данных...
python init_simple.py

echo.
echo ========================================
echo   ВСЕ ГОТОВО!
echo   Для запуска сервера:
echo   1. venv\Scripts\activate
echo   2. python main.py
echo ========================================
pause