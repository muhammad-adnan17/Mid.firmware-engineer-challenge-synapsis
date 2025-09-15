import os
import json
import random
from datetime import datetime, timezone, timedelta
import paho.mqtt.client as mqtt

from function.weather_client import readLastWeather
from function.scheduler import Scheduler
from function.logger_helper import _tzJakartaNowStr, appendMqttRow

BROKER = os.getenv("MQTT_BROKER", "mosquitto.org")
CANDIDATE_NAME = os.getenv("CANDIDATE_NAME", "adnan") 
TOPIC_DATA = f"mqtt/{CANDIDATE_NAME}/data"
TOPIC_CMD = f"mqtt/{CANDIDATE_NAME}/command"

class MqttPublisher:
    def __init__(self):
        self.client = mqtt.Client()
        self.active = True
        self.interval_seconds = 5
        self.scheduler = Scheduler()

        self.client.on_message = self._onMessage
        self.client.on_connect = self._onConnect

    def _onConnect(self, client, userdata, flags, reason_code, properties=None):
        client.subscribe(TOPIC_CMD)

    def _onMessage(self, client, userdata, msg):
        ts = _tzJakartaNowStr()
        try:
            payload = msg.payload.decode("utf-8")
        except Exception:
            payload = str(msg.payload)
        print(f"Timestamp : {ts}\nAction : Subscribe\nTopic : {msg.topic}\nData : {payload}")
        # commands
        text = payload.strip().lower()
        if text == "pause":
            self.active = False
        elif text == "resume":
            self.active = True
        elif text.startswith("set_interval:"):
            try:
                sec = int(text.split(":")[1])
                if sec > 0:
                    self.interval_seconds = sec
                    self.job.setInterval(sec)
            except Exception:
                pass

    def _utcNowStr(self):
        return datetime.utcnow().strftime("%Y-%m-%d %H:%M:%S")

    def _tzJakartaNowStr(self):
        tz = timezone(timedelta(hours=7))
        return datetime.now(tz).strftime("%Y-%m-%d %H:%M:%S")

    def _buildPayload(self):
        w = readLastWeather() or {}
        data = {
            "nama": CANDIDATE_NAME,
            "sensor1": random.randint(0, 100),
            "sensor2": round(random.uniform(0, 1000), 3),
            "sensor3": random.choice([True, False]),
            "sensor4": float(w.get("temp_c") or 0.0),
            "sensor5": float(w.get("humidity_pct") or 0.0),
            "timestamp": self._utcNowStr()
        }
        return data

    def _publishOnce(self):
        ts7 = self._tzJakartaNowStr()
        if not self.active:
            print(f"Timestamp : {ts7}\nAction : Publish\nState : Inactive")
            return

        data = self._buildPayload()
        text = json.dumps(data, separators=(",", ":"))
        info = self.client.publish(TOPIC_DATA, text, qos=0, retain=False)
        status = "Success" if info.rc == mqtt.MQTT_ERR_SUCCESS else f"Failed({info.rc})"
        print(f"Timestamp : {ts7}\nAction : Publish\nTopic : {TOPIC_DATA}\nData : {text}\nState : {status}")
        # Log to CSV
        appendMqttRow(ts7, data["sensor1"], data["sensor2"], data["sensor3"], data["sensor4"], data["sensor5"], status)

    def start(self):
        self.client.connect(BROKER, 1883, keepalive=60)
        self.client.loop_start()
        self.job = self.scheduler.addJob(self._publishOnce, self.interval_seconds)
        print(f"[MQTT] Publishing to broker={BROKER}, topic={TOPIC_DATA}, every {self.interval_seconds}s. Commands on {TOPIC_CMD}.")
        try:
            while True:
                pass
        except KeyboardInterrupt:
            self.client.loop_stop()
            self.client.disconnect()
            print("\n[MQTT] Stopped.")
