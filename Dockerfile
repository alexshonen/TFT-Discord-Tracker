FROM python:3.11-slim

WORKDIR /app

# Empêche Python de mettre en buffer les logs console
ENV PYTHONUNBUFFERED=1

# Installation des dépendances
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copie du code de l'application
COPY . .

# Lancement du superviseur de bot
CMD ["python", "run.py"]
