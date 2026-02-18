import time
import requests
import board
import adafruit_dht
import RPi.GPIO as GPIO
import spidev

# ------------------ ThingSpeak ------------------
API_KEY = "QSZF1VDCO0EKISI5"
THINGSPEAK_URL = "https://api.thingspeak.com/update"

# ------------------ GPIO SETUP ------------------
GPIO.setmode(GPIO.BCM)
GPIO.setwarnings(False)

# Pin definitions
DHT_PIN = board.D4
VIB_PIN = 17
BUZZER_PIN = 27
TRIG = 23
ECHO = 24

GPIO.setup(VIB_PIN, GPIO.IN)
GPIO.setup(BUZZER_PIN, GPIO.OUT)
GPIO.setup(TRIG, GPIO.OUT)
GPIO.setup(ECHO, GPIO.IN)

# ------------------ DHT SENSOR ------------------
dht = adafruit_dht.DHT11(DHT_PIN)

# ------------------ SPI (MCP3008 for ACS712) ------------------
spi = spidev.SpiDev()
spi.open(0, 0)
spi.max_speed_hz = 1350000

def read_adc(channel):
    adc = spi.xfer2([1, (8 + channel) << 4, 0])
    return ((adc[1] & 3) << 8) + adc[2]

# ------------------ ULTRASONIC SENSOR ------------------
def get_distance():
    GPIO.output(TRIG, True)
    time.sleep(0.00001)
    GPIO.output(TRIG, False)

    while GPIO.input(ECHO) == 0:
        pulse_start = time.time()

    while GPIO.input(ECHO) == 1:
        pulse_end = time.time()

    duration = pulse_end - pulse_start
    distance = (duration * 34300) / 2
    return round(distance, 2)

# ------------------ MAIN LOOP ------------------
try:
    while True:
        try:
            temperature = dht.temperature
            humidity = dht.humidity
        except RuntimeError:
            temperature = None
            humidity = None

        vibration = GPIO.input(VIB_PIN)

        # Buzzer ON if vibration detected
        GPIO.output(BUZZER_PIN, vibration)

        distance = get_distance()

        adc_value = read_adc(0)
        voltage = (adc_value * 3.3) / 1023
        current = (voltage - 2.5) / 0.185  # ACS712 5A

        print(
            f"Temp: {temperature}C | "
            f"Humidity: {humidity}% | "
            f"Vibration: {vibration} | "
            f"Distance: {distance} cm | "
            f"Current: {round(current,2)} A"
        )

        payload = {
            "api_key": API_KEY,
            "field1": temperature,
            "field2": humidity,
            "field3": vibration,
            "field4": distance,
            "field5": round(current, 2)
        }

        requests.post(THINGSPEAK_URL, params=payload)
        time.sleep(15)

except KeyboardInterrupt:
    GPIO.cleanup()
