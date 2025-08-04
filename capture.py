import time
import random
import pickle

# Load the trained AI model and vectorizer
with open("model.pkl", "rb") as f:
    model = pickle.load(f)
with open("vectorizer.pkl", "rb") as f:
    vectorizer = pickle.load(f)

# Define some example IP addresses and network actions
IP_POOL = [
    "192.168.1.2", "192.168.1.5", "192.168.1.7",
    "10.8.0.5", "10.8.0.6",
    "203.0.113.45", "198.51.100.23"
]
ACTIONS = [
    "Accessed port 80", "Ping", "HTTP GET", "DNS request", "Login request", "Unauthorized access attempt"
]

print("[*] Simulating network traffic with AI detection...")

# Open the log file in write mode (overwrite each time)
with open("packets_log.txt", "w") as f:
    for _ in range(30):  # Generate 30 logs
        ip = random.choice(IP_POOL)
        action = random.choice(ACTIONS)
        log = f"{time.strftime('%Y-%m-%d %H:%M:%S')} - IP {ip} - {action}"
        
        # Write the log line to the file
        f.write(log + "\n")

        # Prepare the log line as input for AI prediction
        X_test = vectorizer.transform([log])
        pred = model.predict(X_test)[0]

        # Print the result with AI prediction label
        if pred == 1:
            print("⚠️  [AI] Malicious Activity Detected:", log)
        else:
            print("✅ [AI] Normal Activity:", log)

        time.sleep(0.5)  # Slight delay for readability

print("[✓] Fake packet log generated in packets_log.txt with AI labels.")
