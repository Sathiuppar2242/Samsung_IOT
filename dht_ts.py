import time
import board
import adafruit_dht
import requests

# ---------- CONFIG ----------
API_KEY = "BNPIEURS5AJ9X8AC"
THINGSPEAK_URL = "https://api.thingspeak.com/update"
# ----------------------------

# DHT11 on GPIO4
dht = adafruit_dht.DHT11(board.D4)

while True:
    try:
        temperature = dht.temperature
        humidity = dht.humidity

        print(f"Temperature: {temperature:.1f} C | Humidity: {humidity:.1f} %")

        payload = {
            "api_key": API_KEY,
            "field1": temperature,
            "field2": humidity
        }

        response = requests.post(THINGSPEAK_URL, data=payload)

        if response.status_code == 200:
            print("Data sent to ThingSpeak ?")
        else:
            print("Failed to send data ?")

    except RuntimeError:
        print("Sensor read error, retrying...")

    time.sleep(20)  # ThingSpeak minimum = 15 seconds
