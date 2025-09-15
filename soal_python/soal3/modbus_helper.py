from function.weather_client import readLastWeather
from pymodbus.datastore import ModbusSequentialDataBlock, ModbusSlaveContext, ModbusServerContext
from pymodbus.server import StartTcpServer
from pymodbus.client import ModbusTcpClient
import threading, time

PORT = 5020

def _toScaled(value: float) -> int:
    if value is None:
        return 0
    return int(round(float(value) * 100))

class ModbusSlaveApp:
    def __init__(self, host="0.0.0.0", port=PORT):
        self.host = host
        self.port = port
        # Initialize registers: 0=temp*100, 1=humidity*100, 2=status(0/1)
        self.block = ModbusSequentialDataBlock(0, [0, 0, 0])
        store = ModbusSlaveContext(hr=self.block, zero_mode=True)
        self.context = ModbusServerContext(slaves=store, single=True)

    def _updateLoop(self):
        while True:
            w = readLastWeather() or {}
            temp = _toScaled(w.get("temp_c"))
            hum = _toScaled(w.get("humidity_pct"))
            self.block.setValues(0, [temp, hum])
            time.sleep(5)

    def _controlLoop(self):
        # status is read/write; we just ensure it's 0/1
        while True:
            status = self.block.getValues(2, 1)[0]
            status = 1 if status else 0
            self.block.setValues(2, [status])
            time.sleep(0.5)

    def start(self):
        threading.Thread(target=self._updateLoop, daemon=True).start()
        threading.Thread(target=self._controlLoop, daemon=True).start()
        print(f"[Slave] Starting Modbus TCP on {self.host}:{self.port}")
        StartTcpServer(context=self.context, address=(self.host, self.port))

class ModbusMasterApp:
    def __init__(self, host="127.0.0.1", port=PORT):
        self.client = ModbusTcpClient(host=host, port=port)
        self._toggle = 0

    def _readLoop(self):
        while True:
            rr = self.client.read_holding_registers(0, 3)
            if rr.isError():
                print("[Master] Read error:", rr)
            else:
                temp_scaled, hum_scaled, status = rr.registers
                temp = temp_scaled / 100.0
                hum = hum_scaled / 100.0
                print(f"[Master] Read -> Temp: {temp:.2f} °C, Humidity: {hum:.2f} %, Status: {status}")
            time.sleep(5)

    def _writeLoop(self):
        while True:
            self._toggle = 1 - self._toggle
            rq = self.client.write_register(2, self._toggle)
            if rq.isError():
                print("[Master] Write error:", rq)
            else:
                print(f"[Master] Write -> Set status to {self._toggle}")
            time.sleep(30)

    def start(self):
        if not self.client.connect():
            print("[Master] Cannot connect to slave.")
            return
        threading.Thread(target=self._readLoop, daemon=True).start()
        threading.Thread(target=self._writeLoop, daemon=True).start()
        print("[Master] Running. Press Ctrl+C to stop.")
        try:
            while True:
                time.sleep(1)
        except KeyboardInterrupt:
            self.client.close()
            print("\n[Master] Stopped.")
