# fake_gpio_controller.py

button_queue = []

def light_led(color):
    print(f"[LED] {color} ON")

def turn_off_leds():
    print("[LED] All OFF")

def get_pressed_button():
    if button_queue:
        return button_queue.pop(0)
    return None