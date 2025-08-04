import pandas as pd

# Load the packet log
with open("packets_log.txt", "r") as f:
    lines = f.readlines()

# Prepare data
data = []
for line in lines:
    label = 1 if "Unauthorized" in line else 0  # 1 = malicious, 0 = normal
    data.append({"log": line.strip(), "label": label})

# Save to CSV
df = pd.DataFrame(data)
df.to_csv("traffic_dataset.csv", index=False)
print("[✓] Dataset saved as traffic_dataset.csv")
