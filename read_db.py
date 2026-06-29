import sqlite3

# Подключаемся к нашей базе данных
conn = sqlite3.connect("orders.db")
cursor = conn.cursor()

# Пишем классический SQL-запрос: "Выбрать всё из таблицы leads"
cursor.execute("SELECT * FROM leads")
rows = cursor.fetchall()

print("\n=== СПИСОК ЗАЯВОК В БАЗЕ ДАННЫХ SQL ===")
for row in rows:
    print(
        f"ID: {row[0]} | Имя: {row[1]} | Телефон: {row[2]} | Дата: {row[3]}"
    )
print("=======================================\n")

conn.close()
