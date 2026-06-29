import os
import sqlite3
from fastapi import FastAPI, Form
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles

app = FastAPI(title="Студия Градиент API")

DB_NAME = "orders.db"


def init_db():
    """Создаем базу данных и таблицу лидов, если они не созданы."""
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute(
        """
        CREATE TABLE IF NOT EXISTS leads (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            phone TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """
    )
    conn.commit()
    conn.close()


# Инициализируем базу данных при старте
init_db()


@app.get("/")
async def read_index():
    """Отдаем главную страницу сайта."""
    return FileResponse("index.html")


@app.get("/api/test")
async def test_api():
    """Тестовый маршрут для проверки бэкенда."""
    return {"status": "working", "message": "Бэкенд на Python успешно запущен!"}


@app.post("/api/order")
async def create_order(name: str = Form(...), phone: str = Form(...)):
    """Принимаем заявку и записываем её в базу данных SQL."""
    try:
        conn = sqlite3.connect(DB_NAME)
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO leads (name, phone) VALUES (?, ?)", (name, phone)
        )
        conn.commit()
        conn.close()
        return JSONResponse(
            status_code=200,
            content={"status": "success", "message": "Заявка сохранена в SQL!"},
        )
    except Exception as e:
        return JSONResponse(
            status_code=500,
            content={"status": "error", "message": f"Ошибка БД: {str(e)}"},
        )


# Подключаем папки со статикой (только в самом конце файла!)
if os.path.exists("images"):
    app.mount("/images", StaticFiles(directory="images"), name="images")

app.mount("/", StaticFiles(directory="."), name="root")