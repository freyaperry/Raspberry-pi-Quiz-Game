import RPi.GPIO as GPIO

LED_PINS = {
    "red": 17,
    "blue": 22,
    "green": 5,
    "yellow": 13
}

BUTTON_PINS = {
    "red": 27,
    "blue": 23,
    "green": 6,
    "yellow": 19
}

GPIO.setmode(GPIO.BCM)

for pin in LED_PINS.values():
    GPIO.setup(pin, GPIO.OUT)

for pin in BUTTON_PINS.values():
    GPIO.setup(pin, GPIO.IN, pull_up_down=GPIO.PUD_UP)


def light_led(color):
    GPIO.output(LED_PINS[color], True)


def turn_off_leds():
    for pin in LED_PINS.values():
        GPIO.output(pin, False)


def get_pressed_button():
    for color, pin in BUTTON_PINS.items():
        if GPIO.input(pin) == False:
            return color
    return None