FROM python:3.10-slim

WORKDIR /app

# Installation des dépendances système
RUN apt-get update && apt-get install -y \
    gcc \
    python3-dev \
    && rm -rf /var/lib/apt/lists/*

# Installation des dépendances Python
COPY scripts/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copie des scripts
COPY scripts /app/scripts

CMD ["python", "/app/scripts/main.py"]