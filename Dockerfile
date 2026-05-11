FROM postgres:15-bookworm

WORKDIR /app

ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1
ENV DATABASE_URL=postgresql://postgres:postgres@127.0.0.1:5432/seal_system
ENV SECRET_KEY=your-secret-key-change-in-production
ENV ALGORITHM=HS256
ENV ACCESS_TOKEN_EXPIRE_MINUTES=30
ENV POSTGRES_USER=postgres
ENV POSTGRES_PASSWORD=postgres
ENV POSTGRES_DB=seal_system

RUN rm -f /etc/apt/sources.list.d/pgdg.list && apt-get update --allow-releaseinfo-change && apt-get install -y --no-install-recommends python3 python3-pip python3-dev gcc git ca-certificates && rm -rf /var/lib/apt/lists/*

RUN update-alternatives --install /usr/bin/python python /usr/bin/python3 1

COPY requirements.txt .
RUN pip install --no-cache-dir --break-system-packages -r requirements.txt

COPY . .

RUN git init && git config user.email "docker@example.com" && git config user.name "Docker Baseline" && git add . && git commit -m "Initial project state"

EXPOSE 8000

COPY scripts/docker-entrypoint.sh /docker-entrypoint.sh
RUN chmod +x /docker-entrypoint.sh

CMD ["/docker-entrypoint.sh"]