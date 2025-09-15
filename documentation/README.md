# Synapsis Mid. Firmware Engineer — Challenge (Solution)

Struktur sesuai instruksi:
- `soal_python/soal1` — **Flask REST API + MySQL (CRUD nodeDB)**
- `soal_python/soal2` — **Scheduler tanpa library + OpenWeather sampling**
- `soal_python/soal3` — **Modbus TCP/IP (Slave & Master)**
- `soal_python/soal4` — **MQTT Publish/Subscribe + CSV logging + command control**
- `soal_python/function` — **fungsi pendukung (DB helper, scheduler, weather client, logger, utils)**
- `soal_python/log` — **output `data_weather.json` dan `mqtt_log_YYMMDD.csv`**
- `soal_python/database/ProjectDB.sql` — **dump MySQL**
- `soal_wokwi/` — **sketch ESP32-S3 & `link.txt` untuk share link Wokwi**
- `documentation/requirement.txt` — **daftar dependencies**
- `documentation/video/` — **(isi sendiri) screen record per soal**

> **Penamaan** mengikuti aturan: snake_case untuk variabel & file, UPPER_CASE untuk konstanta, camelCase untuk fungsi/method, PascalCase untuk class, string pakai kutip ganda, jarak antar fungsi/class 2 blank line.

---

## Cara Jalanin (Python)

### 0) Persiapan
- Python 3.10+ direkomendasikan
- Buat virtualenv, lalu install:  
  ```bash
  pip install -r documentation/requirement.txt
  ```

### 1) MySQL + Flask (soal 1)
- Buat database & tabel:
  ```bash
  mysql -u root -p < soal_python/database/ProjectDB.sql
  ```
- Set env (opsional jika non-default):
  ```bash
  set DB_HOST=127.0.0.1
  set DB_PORT=3306
  set DB_USER=root
  set DB_PASSWORD=yourpass
  set DB_NAME=ProjectDB
  ```
- Jalankan API:
  ```bash
  python -m soal_python.soal1.app
  ```
- Endpoint (port 8080):
  - GET  `/api/read/node`
  - POST `/api/create/node`  body: `{"name":"Node A"}`
  - PUT  `/api/update/node`  body: `{"id":"NODE-xxxxx","name":"New Name"}`
  - DELETE `/api/delete/node` body: `{"id":"NODE-xxxxx"}`

### 2) Scheduler + OpenWeather (soal 2)
- Set API key: `set OPENWEATHER_API_KEY=YOUR_KEY`
- Jalankan:
  ```bash
  python -m soal_python.soal2.main
  ```
- Input interval dalam detik (>0). Hasil:
  - Console print success/failed (format sesuai brief)
  - Tersimpan ke `soal_python/log/data_weather.json`

### 3) Modbus TCP/IP (soal 3)
- Jalankan **Slave** (port 5020):
  ```bash
  python -m soal_python.soal3.slave_main
  ```
- Jalankan **Master** (bisa di terminal lain):
  ```bash
  python -m soal_python.soal3.master_main
  ```
- Register **Holding**:
  - `0` = suhu (float 2 desimal → disimpan skala *100* sebagai integer 16-bit)
  - `1` = kelembaban (float 2 desimal → skala *100*)
  - `2` = status perangkat (0/1) read-write
- Slave update suhu & RH setiap 5 detik dari `data_weather.json`.
- Master baca setiap 5 detik & tulis toggle status tiap 30 detik.

### 4) MQTT + Logging + Command (soal 4)
- (Opsional) set env:
  ```bash
  set MQTT_BROKER=mosquitto.org
  set CANDIDATE_NAME=maloney
  ```
- Jalankan:
  ```bash
  python -m soal_python.soal4.main
  ```
- Publikasi ke `mqtt/<name>/data` tiap 5 detik, log CSV ke `soal_python/log/mqtt_log_YYMMDD.csv`.
- Subscribe ke `mqtt/<name>/command` untuk kontrol:
  - `pause` → hentikan publish
  - `resume` → lanjutkan publish
  - `set_interval:<seconds>` → ubah interval kirim

> **Format console print** mengikuti brief untuk Publish aktif/tidak aktif dan Subscribe.

---

## Wokwi ESP32-S3 (soal 5)
- Buka https://wokwi.com/projects/new/esp32-s3
- Tambahkan **DHT22** di GPIO 15, **DS1307** I2C (SDA=21, SCL=22)
- Tambahkan library: DHT sensor library, Adafruit Unified Sensor, RTClib, PubSubClient, ArduinoJson
- Paste `soal_wokwi/sketch.ino`
- Save & **Share link**, lalu paste link ke `soal_wokwi/link.txt`

---

## Catatan Teknis
- **OpenWeather**: metric (°C). Print GMT+7. Data disimpan ke JSON untuk dipakai di Modbus & MQTT.
- **Modbus float 2 desimal**: dikirim via holding register 16-bit sebagai integer skala *100* → akurat 2 desimal, kompatibel tools umum.
- **MQTT logging CSV**: timestamp GMT+7, status publish Success/Failed.

Semoga membantu proses review 🚀
