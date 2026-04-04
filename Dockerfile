FROM python:3.12-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

RUN mkdir -p /app/instance /app/static/uploads

ENV PYTHONPATH=/app
ENV FLASK_APP=run.py

EXPOSE 5000

CMD ["python", "run.py"]
