FROM python:3.14-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY client.py .

# Show print() output immediately in "docker compose logs" (no buffering)
ENV PYTHONUNBUFFERED=1

# The role (normal / web / attacker) comes from the CLIENT_ROLE environment variable
CMD ["uvicorn", "app:app", "--host", "0.0.0.0", "--port", "8000"]
CMD ["python", "client.py"]