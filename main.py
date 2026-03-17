import os
import uuid
from datetime import datetime
from typing import List
from fastapi import FastAPI, UploadFile, HTTPException, File
from fastapi.responses import FileResponse

app = FastAPI()

# Папка для зберігання фото
UPLOAD_DIR = "uploaded_photos"
os.makedirs(UPLOAD_DIR, exist_ok=True)

# Словник для зберігання метаданих: {filename: upload_time}
photos_metadata = {}

# Константи для валідації
MAX_FILE_SIZE = 5 * 1024 * 1024  # 5MB
ALLOWED_EXTENSIONS = ["image/jpeg", "image/png"]

@app.post("/photos/upload")
async def upload_photo(file: UploadFile = File(...)):
    # 1. Валідація типу файлу
    if file.content_type not in ALLOWED_EXTENSIONS:
        raise HTTPException(status_code=400, detail="Дозволені лише JPEG та PNG")

    # 2. Валідація розміру (читаємо вміст для перевірки)
    contents = await file.read()
    if len(contents) > MAX_FILE_SIZE:
        raise HTTPException(status_code=400, detail="Файл занадто великий (макс. 5MB)")

    # 3. Створення унікального імені
    extension = file.filename.split(".")[-1]
    unique_filename = f"{uuid.uuid4()}.{extension}"
    file_path = os.path.join(UPLOAD_DIR, unique_filename)

    # 4. Збереження файлу
    with open(file_path, "wb") as f:
        f.write(contents)

    # Зберігаємо час завантаження для сортування
    photos_metadata[unique_filename] = datetime.now()

    return {"filename": unique_filename, "message": "Фото завантажено успішно"}

@app.get("/photos/list")
async def list_photos():
    # Сортування: нові першими (за часом завантаження)
    sorted_photos = sorted(
        photos_metadata.keys(), 
        key=lambda x: photos_metadata[x], 
        reverse=True
    )
    
    # Формуємо список URL (припускаємо локальний хост)
    urls = [f"/photos/{name}" for name in sorted_photos]
    return {"photos": urls}

@app.get("/photos/{filename}")
async def get_photo(filename: str):
    file_path = os.path.join(UPLOAD_DIR, filename)
    
    if not os.path.exists(file_path):
        raise HTTPException(status_code=404, detail="Фото не знайдено")
        
    return FileResponse(file_path)