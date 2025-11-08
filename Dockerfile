FROM python:3.11-slim

ENV PYTHONUNBUFFERED=1 \
    PYTHONNOUSERSITE=1 \
    POETRY_VERSION=2.1.4 \
    POETRY_VIRTUALENVS_PATH=/app/.venv \
    POETRY_NO_INTERACTION=1 \
    POETRY_CONFIG_VIRTUALENVS_CREATE=false

WORKDIR /app

COPY pyproject.toml poetry.lock ./

RUN pip install --no-cache-dir "poetry==${POETRY_VERSION}"

RUN sed -i '/^readme =/d' pyproject.toml && \
    sed -i '/^license =/d' pyproject.toml

RUN POETRY_INSTALLER_SKIP_PACKAGES=1 \
    poetry config installer.parallel false && \
    poetry config virtualenvs.create false && \
    poetry install --no-root --no-ansi --no-interaction

COPY . .

CMD ["poetry", "run", "python", "src/manage.py", "runserver", "0.0.0.0:8000"]
