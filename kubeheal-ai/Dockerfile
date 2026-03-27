FROM python:3.9-slim

WORKDIR /app

# Install ML and Kubernetes libraries
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy your model and the monitoring script
COPY anomaly_detection_model.pkl .
COPY monitor_and_heal.py .

# Run the healer
CMD ["python", "monitor_and_heal.py"]
