FROM python:3.11-slim
WORKDIR /app
COPY . .
CMD ["sh", "-c", "python train.py && python main.py"]