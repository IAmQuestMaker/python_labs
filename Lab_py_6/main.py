import sqlite3
import json
import xml.etree.ElementTree as ET
from fastapi import FastAPI, HTTPException, Request, Form, UploadFile, File
from fastapi.templating import Jinja2Templates
from fastapi.responses import HTMLResponse, JSONResponse, Response
from typing import List, Dict, Any
import os

# ---------------------------- Инициализация приложения ----------------------------
app = FastAPI(title="Архитектурная БД")
templates = Jinja2Templates(directory="templates")

# ---------------------------- Работа с БД ---------------------------------------
DB_NAME = "architecture.db"

def get_db_connection():
    """Создаёт соединение с SQLite и возвращает объект connection"""
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row  # чтобы обращаться по именам колонок
    return conn

def init_db():
    """Создаёт таблицы и заполняет их начальными данными, если БД пустая"""
    conn = get_db_connection()
    cursor = conn.cursor()

    # Таблица "Стили архитектуры"
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS styles (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL UNIQUE,
            description TEXT,
            era TEXT
        )
    ''')

    # Таблица "Архитекторы"
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS architects (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            birth_year INTEGER,
            style_id INTEGER,
            FOREIGN KEY (style_id) REFERENCES styles (id) ON DELETE SET NULL
        )
    ''')

    # Таблица "Здания"
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS buildings (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            location TEXT,
            year INTEGER,
            architect_id INTEGER,
            style_id INTEGER,
            FOREIGN KEY (architect_id) REFERENCES architects (id) ON DELETE SET NULL,
            FOREIGN KEY (style_id) REFERENCES styles (id) ON DELETE SET NULL
        )
    ''')

    # Заполнение данными, если таблицы пусты
    cursor.execute("SELECT COUNT(*) FROM styles")
    if cursor.fetchone()[0] == 0:
        cursor.executemany(
            "INSERT INTO styles (name, description, era) VALUES (?, ?, ?)",
            [
                ("Классицизм", "Опора на античные образы, симметрия, колонны", "XVIII – начало XIX в."),
                ("Готика", "Стрельчатые арки, витражи, высокие башни", "XII–XVI вв."),
                ("Модерн", "Плавные линии, растительные орнаменты, новые материалы", "конец XIX – начало XX в.")
            ]
        )

    cursor.execute("SELECT COUNT(*) FROM architects")
    if cursor.fetchone()[0] == 0:
        # Получаем id стилей
        cursor.execute("SELECT id FROM styles WHERE name='Классицизм'")
        classic_id = cursor.fetchone()[0]
        cursor.execute("SELECT id FROM styles WHERE name='Готика'")
        gothic_id = cursor.fetchone()[0]

        cursor.executemany(
            "INSERT INTO architects (name, birth_year, style_id) VALUES (?, ?, ?)",
            [
                ("Карл Росси", 1775, classic_id),
                ("Огюст Монферран", 1786, classic_id),
                ("Эжен Виолле-ле-Дюк", 1814, gothic_id)
            ]
        )

    cursor.execute("SELECT COUNT(*) FROM buildings")
    if cursor.fetchone()[0] == 0:
        cursor.execute("SELECT id FROM architects WHERE name='Карл Росси'")
        rossi_id = cursor.fetchone()[0]
        cursor.execute("SELECT id FROM architects WHERE name='Огюст Монферран'")
        montferrand_id = cursor.fetchone()[0]
        cursor.execute("SELECT id FROM styles WHERE name='Классицизм'")
        classic_id = cursor.fetchone()[0]
        cursor.execute("SELECT id FROM styles WHERE name='Модерн'")
        modern_id = cursor.fetchone()[0]

        cursor.executemany(
            "INSERT INTO buildings (name, location, year, architect_id, style_id) VALUES (?, ?, ?, ?, ?)",
            [
                ("Главный штаб", "Санкт-Петербург", 1828, rossi_id, classic_id),
                ("Исаакиевский собор", "Санкт-Петербург", 1858, montferrand_id, classic_id),
                ("Дом компании Зингер", "Санкт-Петербург", 1904, None, modern_id)  # архитектор не указан
            ]
        )

    conn.commit()
    conn.close()

# Вызываем инициализацию при старте приложения
@app.on_event("startup")
def startup():
    init_db()

# ---------------------------- Статистические запросы (SELECT) ----------------------------
def get_statistics():
    """Возвращает результаты трёх статистических запросов"""
    conn = get_db_connection()
    cursor = conn.cursor()

    # 1. Количество зданий по стилям
    cursor.execute('''
        SELECT s.name as style, COUNT(b.id) as building_count
        FROM styles s
        LEFT JOIN buildings b ON s.id = b.style_id
        GROUP BY s.id
        ORDER BY building_count DESC
    ''')
    count_by_style = [dict(row) for row in cursor.fetchall()]

    # 2. Средний год постройки зданий для каждого архитектора
    cursor.execute('''
        SELECT a.name as architect, AVG(b.year) as avg_year
        FROM architects a
        LEFT JOIN buildings b ON a.id = b.architect_id
        GROUP BY a.id
        HAVING AVG(b.year) IS NOT NULL
    ''')
    avg_year_by_architect = [dict(row) for row in cursor.fetchall()]

    # 3. Архитекторы, у которых больше 2 зданий (в нашем примере нет, но для демонстрации)
    # Изменим критерий: больше 0 зданий, чтобы было не пусто
    cursor.execute('''
        SELECT a.name, COUNT(b.id) as buildings_count
        FROM architects a
        LEFT JOIN buildings b ON a.id = b.architect_id
        GROUP BY a.id
        HAVING COUNT(b.id) > 0
    ''')
    architects_with_buildings = [dict(row) for row in cursor.fetchall()]

    conn.close()
    return {
        "count_by_style": count_by_style,
        "avg_year_by_architect": avg_year_by_architect,
        "architects_with_buildings": architects_with_buildings
    }

# ---------------------------- Endpoints для получения данных ----------------------------
@app.get("/styles", response_model=List[Dict])
def get_styles():
    conn = get_db_connection()
    styles = conn.execute("SELECT * FROM styles").fetchall()
    conn.close()
    return [dict(style) for style in styles]

@app.get("/architects", response_model=List[Dict])
def get_architects():
    conn = get_db_connection()
    architects = conn.execute("SELECT * FROM architects").fetchall()
    conn.close()
    return [dict(arch) for arch in architects]

@app.get("/buildings", response_model=List[Dict])
def get_buildings():
    conn = get_db_connection()
    buildings = conn.execute("SELECT * FROM buildings").fetchall()
    conn.close()
    return [dict(b) for b in buildings]

# ---------------------------- Endpoints для добавления записей ----------------------------
@app.post("/styles")
def add_style(name: str = Form(...), description: str = Form(None), era: str = Form(None)):
    conn = get_db_connection()
    try:
        conn.execute(
            "INSERT INTO styles (name, description, era) VALUES (?, ?, ?)",
            (name, description, era)
        )
        conn.commit()
        return {"message": "Стиль добавлен"}
    except sqlite3.IntegrityError:
        raise HTTPException(status_code=400, detail="Стиль с таким именем уже существует")
    finally:
        conn.close()

@app.post("/architects")
def add_architect(name: str = Form(...), birth_year: int = Form(None), style_id: int = Form(None)):
    conn = get_db_connection()
    # Проверяем, существует ли style_id
    if style_id:
        style = conn.execute("SELECT id FROM styles WHERE id = ?", (style_id,)).fetchone()
        if not style:
            raise HTTPException(status_code=400, detail="Указанный стиль не найден")
    conn.execute(
        "INSERT INTO architects (name, birth_year, style_id) VALUES (?, ?, ?)",
        (name, birth_year, style_id)
    )
    conn.commit()
    conn.close()
    return {"message": "Архитектор добавлен"}

@app.post("/buildings")
def add_building(
    name: str = Form(...),
    location: str = Form(None),
    year: int = Form(None),
    architect_id: int = Form(None),
    style_id: int = Form(None)
):
    conn = get_db_connection()
    # Проверяем внешние ключи
    if architect_id:
        arch = conn.execute("SELECT id FROM architects WHERE id = ?", (architect_id,)).fetchone()
        if not arch:
            raise HTTPException(status_code=400, detail="Архитектор не найден")
    if style_id:
        style = conn.execute("SELECT id FROM styles WHERE id = ?", (style_id,)).fetchone()
        if not style:
            raise HTTPException(status_code=400, detail="Стиль не найден")
    conn.execute(
        "INSERT INTO buildings (name, location, year, architect_id, style_id) VALUES (?, ?, ?, ?, ?)",
        (name, location, year, architect_id, style_id)
    )
    conn.commit()
    conn.close()
    return {"message": "Здание добавлено"}

# ---------------------------- HTML форма и вывод содержимого таблиц ----------------------------
@app.get("/", response_class=HTMLResponse)
def main_page(request: Request):
    conn = get_db_connection()
    styles = conn.execute("SELECT * FROM styles").fetchall()
    architects = conn.execute("SELECT * FROM architects").fetchall()
    buildings = conn.execute("SELECT * FROM buildings").fetchall()
    stats = get_statistics()
    conn.close()
    return templates.TemplateResponse(
        "index.html",
        {
            "request": request,
            "styles": styles,
            "architects": architects,
            "buildings": buildings,
            "stats": stats
        }
    )

# ---------------------------- Экспорт таблицы (XML/JSON) ----------------------------
@app.get("/export/{table_name}")
def export_table(table_name: str, format: str = "json"):
    allowed_tables = ["styles", "architects", "buildings"]
    if table_name not in allowed_tables:
        raise HTTPException(status_code=404, detail="Таблица не существует")

    conn = get_db_connection()
    rows = conn.execute(f"SELECT * FROM {table_name}").fetchall()
    conn.close()
    data = [dict(row) for row in rows]

    if format == "json":
        return JSONResponse(content=data)
    elif format == "xml":
        root = ET.Element("data")
        table_elem = ET.SubElement(root, table_name)
        for row in data:
            record = ET.SubElement(table_elem, "record")
            for key, value in row.items():
                field = ET.SubElement(record, key)
                field.text = str(value) if value is not None else ""
        xml_str = ET.tostring(root, encoding="unicode")
        return Response(content=xml_str, media_type="application/xml")
    else:
        raise HTTPException(status_code=400, detail="Формат должен быть json или xml")

# ---------------------------- Импорт таблицы (XML/JSON) ----------------------------
@app.post("/import/{table_name}")
async def import_table(table_name: str, file: UploadFile = File(...)):
    allowed_tables = ["styles", "architects", "buildings"]
    if table_name not in allowed_tables:
        raise HTTPException(status_code=404, detail="Таблица не существует")

    content = await file.read()
    file_type = file.filename.split(".")[-1].lower()

    try:
        if file_type == "json":
            data = json.loads(content)
            if not isinstance(data, list):
                raise ValueError("JSON должен содержать список записей")
        elif file_type == "xml":
            root = ET.fromstring(content)
            table_elem = root.find(table_name)
            if table_elem is None:
                raise ValueError(f"Корневой элемент <{table_name}> не найден в XML")
            data = []
            for record in table_elem.findall("record"):
                row = {}
                for field in record:
                    row[field.tag] = field.text
                data.append(row)
        else:
            raise HTTPException(status_code=400, detail="Поддерживаются только JSON и XML")

        # Валидация полей (упрощённая)
        conn = get_db_connection()
        cursor = conn.cursor()
        # Получаем список столбцов таблицы (без id, так как он автоинкрементный)
        cursor.execute(f"PRAGMA table_info({table_name})")
        columns = [col[1] for col in cursor.fetchall() if col[1] != "id"]

        inserted = 0
        for row in data:
            # Проверяем, что все необходимые поля присутствуют
            if not all(col in row for col in columns if row.get(col) is not None):
                continue  # пропускаем некорректные записи
            # Формируем INSERT
            placeholders = ",".join(["?"] * len(columns))
            col_names = ",".join(columns)
            values = [row.get(col) for col in columns]
            try:
                cursor.execute(f"INSERT INTO {table_name} ({col_names}) VALUES ({placeholders})", values)
                inserted += 1
            except sqlite3.IntegrityError:
                # игнорируем конфликт (например, дубликат имени стиля)
                continue
        conn.commit()
        conn.close()
        return {"message": f"Импортировано {inserted} записей из {len(data)}"}
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Ошибка импорта: {str(e)}")