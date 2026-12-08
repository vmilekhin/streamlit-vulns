import streamlit as st
import os

st.title("📁 ML File Loader (Уязвимая версия)")
st.write("Этот сервис читает файлы из папки user_uploads для анализа нейросетью.")

# Создаем папку и файл для демонстрации нормальной работы
os.makedirs("user_uploads", exist_ok=True)
with open("user_uploads/data.txt", "w") as f:
    f.write("Это безопасный файл с данными для ML-модели.")

# Параметр URL
query_params = st.query_params
file_path = query_params.get("file", "user_uploads/data.txt")

# УЯЗВИМЫЙ КОД
try:
    with open(file_path, "r", encoding="utf-8", errors="ignore") as f:
        content = f.read()
    st.success(f"Файл `{file_path}` успешно прочитан:")
    st.code(content[:500])
except Exception as e:
    st.error(f"Ошибка чтения файла: {e}")

st.info("💡 Попробуйте изменить параметр URL: `?file=../../../../etc/passwd`")
