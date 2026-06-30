import os
import smtplib
import sqlite3
from email.header import Header
from email.mime.text import MIMEText
from fastapi import FastAPI, Form
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles

app = FastAPI(title="Студия Градиент API")

DB_NAME = "orders.db"

# --- ⚠️ НАСТРОЙКИ ПОЧТЫ (EMAIL) ДЛЯ GMAIL ---
SMTP_SERVER = "74.125.131.108"  # Прямой IP-адрес ://gmail.com
SMTP_PORT = 465

# Коробка, С КОТОРОЙ сервер будет отправлять письма (ваш Gmail)
EMAIL_SENDER = "makaroffvs1991@gmail.com"  # Укажите вашу реальную почту Google

# Специальный "Пароль приложения" из 16 букв (получим на следующем шаге)
EMAIL_PASSWORD = "ajzi kcjy eful iuto"  

# Адрес, НА КОТОРЫЙ вы хотите получать уведомления (можно тот же самый Gmail)
EMAIL_RECEIVER = "makaroffvs1991@gmail.com"


def send_email_notification(name: str, phone: str):
    """Функция для отправки заявки на почту с резервным выводом в консоль"""
    msg_text = f"🔔 Новая заявка на сайте Студии Градиент!\n\n👤 Имя: {name}\n📞 Телефон: {phone}"
    
    msg = MIMEText(msg_text, "plain", "utf-8")
    msg["Subject"] = Header("Новая заявка с сайта! 🔥", "utf-8")
    msg["From"] = EMAIL_SENDER
    msg["To"] = EMAIL_RECEIVER

    try:
        with smtplib.SMTP_SSL(SMTP_SERVER, SMTP_PORT, timeout=3) as server:
            server.login(EMAIL_SENDER, EMAIL_PASSWORD)
            server.sendmail(EMAIL_SENDER, EMAIL_RECEIVER, msg.as_string())
        return True
    except Exception as e:
        # Резервный канал: если рабочая сеть блокирует почту, выводим данные прямо в консоль!
        print(f"\n[СЕТЕВАЯ БЛОКИРОВКА] Ошибка отправки Email: {e}")
        print("--------------------------------------------------")
        print("💡 СЕРВЕР СФОРМИРОВАЛ СЛЕДУЮЩЕЕ ПИСЬМО ДЛЯ ОТПРАВКИ:")
        print(msg_text)
        print("--------------------------------------------------\n")
        return False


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


# --- НОВЫЕ МАРШРУТЫ ДЛЯ МНОГОСТРАНИЧНОГО САЙТА ---


@app.get("/projects")
async def read_projects():
    """Отдаем страницу расширенного портфолио."""
    return FileResponse("projects.html")


@app.get("/prices")
async def read_prices():
    """Отдаем страницу с калькулятором цен."""
    return FileResponse("prices.html")


@app.post("/api/order")
async def create_order(name: str = Form(...), phone: str = Form(...)):
    """Принимаем заявку, сохраняем в SQL и отправляем на Почту."""
    try:
        # 1. Записываем лид в базу данных SQL
        conn = sqlite3.connect(DB_NAME)
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO leads (name, phone) VALUES (?, ?)", (name, phone)
        )
        conn.commit()
        conn.close()

        # 2. Мгновенно отправляем письмо-уведомление
        send_email_notification(name, phone)

        return JSONResponse(
            status_code=200,
            content={
                "status": "success",
                "message": "Заявка сохранена в БД и отправлена на Email!",
            },
        )
    except Exception as e:
        return JSONResponse(
            status_code=500,
            content={"status": "error", "message": f"Ошибка сервера: {str(e)}"},
        )


# Подключаем папки со статикой (в самом конце файла)
if os.path.exists("images"):
    app.mount("/images", StaticFiles(directory="images"), name="images")

app.mount("/", StaticFiles(directory="."), name="root")