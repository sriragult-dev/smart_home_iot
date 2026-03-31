FROM python:3.9

WORKDIR /app/backend
COPY backend/requirements.txt ./
RUN pip install --no-cache-dir -r requirements.txt

# Copy everything
COPY . /app

EXPOSE 7860

# Start from backend dir
CMD ["gunicorn", "-b", "0.0.0.0:7860", "app:app"]
