# Contexte de construction : la racine du dépôt.
FROM python:3.13-slim
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
WORKDIR /srv/backend
COPY backend/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY backend/ /srv/backend/
COPY data/ /srv/data/
RUN useradd --system --no-create-home app
USER app
EXPOSE 8000
CMD ["sh", "entrypoint.sh"]
