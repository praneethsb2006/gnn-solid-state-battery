import os
import re

dashboard_path = r"d:\GNN\frontend\src\pages\DashboardPage.jsx"
with open(dashboard_path, "r", encoding="utf-8") as f:
    content = f.read()

pattern = r"(predictionClipped:\s*response\.predictionClipped,)\s*(};)"
replacement = r"\1\n          batteryFeasibility: response.batteryFeasibility,\n        \2"

if re.search(pattern, content):
    content_new = re.sub(pattern, replacement, content)
    with open(dashboard_path, "w", encoding="utf-8") as f:
        f.write(content_new)
    print("Patched DashboardPage.jsx nextPrediction successfully via regex.")
else:
    print("Regex failed. Let's dump the context.")
