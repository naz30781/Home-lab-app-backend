FROM python:3.12-slim

WORKDIR /source

COPY requirements.txt .
RUN pip3 install -r requirements.txt

COPY app /source/app
RUN useradd --no-create-home appuser
USER appuser
EXPOSE 8000
CMD ["python", "-m", "uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
