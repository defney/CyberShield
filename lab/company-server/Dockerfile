# Start from an official, lightweight Python image
FROM python:3.14-slim

# All following commands run inside /app in the container
WORKDIR /app

# Install dependencies first (this layer is cached if requirements.txt does not change)
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy the application code
COPY app.py .

# Document that the server listens on port 8000
EXPOSE 8000

# Start the server. 0.0.0.0 = accept connections from other containers, not only from itself
CMD ["uvicorn", "app:app", "--host", "0.0.0.0", "--port", "8000"]