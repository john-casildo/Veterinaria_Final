# 1. Usar una imagen base oficial de Python
FROM python:3.11-slim

# 2. Establecer el directorio de trabajo dentro del contenedor
WORKDIR /code

# 3. Copiar el archivo de requerimientos e instalar dependencias
COPY requirements.txt .
RUN pip install --no-cache-dir --upgrade pip && \
    pip install --no-cache-dir -r requirements.txt

# 4. Copiar todo el código de nuestra aplicación
COPY ./app /code/app
COPY ./alembic /code/alembic
COPY ./scripts /code/scripts
COPY ./alembic.ini /code/alembic.ini

# 5. Exponer el puerto que usará Uvicorn
EXPOSE 8000

# 6. Comando para ejecutar la aplicación
# uvicorn app.main:app -> Ejecuta el objeto 'app' de FastAPI desde 'app/main.py'
# --host 0.0.0.0 -> Permite conexiones desde fuera del contenedor
# --port 8000 -> El puerto interno
# --reload -> Reinicia el servidor automáticamente con cambios (ideal para desarrollo)
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000", "--reload"]