from function.scheduler import Scheduler
from function.weather_client import WeatherSampler
from function.utils import parsePositiveInt

def main():
    print("Masukkan interval sampling (detik, >0): ", end="")
    user_input = input().strip()
    try:
        interval = parsePositiveInt(user_input)
    except Exception as exc:
        print("Input tidak valid:", exc)
        return

    city = "Jakarta"
    sampler = WeatherSampler(city)
    sched = Scheduler()
    sched.addJob(sampler.sampleOnce, interval)

    print(f"Start sampling OpenWeather untuk kota '{city}' setiap {interval} detik. Tekan Ctrl+C untuk berhenti.")
    # Keep process alive
    try:
        while True:
            pass
    except KeyboardInterrupt:
        print("\nProgram selesai.")

if __name__ == "__main__":
    main()
