FROM python:3.10-slim

WORKDIR /app

COPY requirements.txt .

# Install dependencies needed for scikit-learn
RUN apt-get update && apt-get install -y build-essential

RUN pip install --no-cache-dir -r requirements.txt

COPY . .

CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
