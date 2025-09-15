import os
import csv
from datetime import datetime, timezone, timedelta

LOG_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "log")

def _tzJakartaNowStr():
    tz = timezone(timedelta(hours=7))
    return datetime.now(tz).strftime("%Y-%m-%d %H:%M:%S")

def getMqttCsvPath():
    os.makedirs(LOG_DIR, exist_ok=True)
    fname = datetime.now().strftime("mqtt_log_%y%m%d.csv")
    return os.path.join(LOG_DIR, fname)

def appendMqttRow(timestamp_gmt7: str, s1, s2, s3, s4, s5, status: str):
    path = getMqttCsvPath()
    file_exists = os.path.exists(path)
    with open(path, "a", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        if not file_exists:
            w.writerow(["timestamp", "sensor1", "sensor2", "sensor3", "sensor4", "sensor5", "status"])
        w.writerow([timestamp_gmt7, s1, s2, s3, s4, s5, status])
