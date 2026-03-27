import joblib
import numpy as np
import os
import time  # Added for the loop delay
from kubernetes import client, config

# 1. Load your pre-trained model
print("KubeHeal-AI: Loading Model...")
model = joblib.load('anomaly_detection_model.pkl')

# 2. Initialize Kubernetes client
if 'KUBERNETES_SERVICE_HOST' in os.environ:
    config.load_incluster_config()
else:
    config.load_kube_config()

v1 = client.CoreV1Api()
namespace = "multi-tier-app"
label_selector = "tier=backend"

# 3. THE INFINITE LOOP: This keeps the pod from exiting
print(f"KubeHeal-AI: Starting monitor on namespace '{namespace}'...")

while True:
    try:
        pods = v1.list_namespaced_pod(namespace=namespace, label_selector=label_selector)
        
        if not pods.items:
            print("No pods found matching the selector. Waiting...")
        
        for pod in pods.items:
            pod_name = pod.metadata.name

            # Simulation Logic
            cpu_usage = 95.0 if "8nvz5" in pod_name else 50.0
            memory_usage = 80.0 if "8nvz5" in pod_name else 60.0

            data = np.array([[cpu_usage, memory_usage]])
            prediction = model.predict(data)

            if prediction[0] == -1:
                print(f"!!! AI Anomaly detected in Pod: {pod_name} !!!")
                v1.delete_namespaced_pod(name=pod_name, namespace=namespace)
                print(f"Action Complete: {pod_name} deleted.")
            else:
                print(f"Pod {pod_name} is healthy (CPU: {cpu_usage}%).")
                
    except Exception as e:
        print(f"Monitoring Error: {e}")

    # Wait 60 seconds before checking again
    print("Loop complete. Sleeping for 60 seconds...")
    time.sleep(60)
