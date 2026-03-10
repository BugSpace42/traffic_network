@echo off
chcp 65001 >nul
echo ========================================
echo   ЗАПУСК СЕРВЕРА
echo ========================================
echo.

echo Активируем виртуальное окружение...
call venv\Scripts\activate.bat

echo.
echo Запускаем сервер...
echo.
echo ========================================
echo   Сервер доступен по адресу:
echo   http://localhost:8000/docs
echo ========================================
echo.

python main.py
pause