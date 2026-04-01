#game.py
import time
from gpio_controller import get_pressed_button, light_led, turn_off_leds

#change later when implementing ecrything + imcorporate everything together correctly



questions = [
    {
        "question": "Capital of France?",
        "options": {
            "red": "Berlin",
            "blue": "Paris",
            "green": "Madrid",
            "yellow": "Rome"
        },
        "answer": "blue"
    },
    {
        "question": "5 + 5 = ?",
        "options": {
            "red": "10",
            "blue": "12",
            "green": "15",
            "yellow": "20"
        },
        "answer": "red"
    }
]


def countdown():
    print("3...")
    time.sleep(1)
    print("2...")
    time.sleep(1)
    print("1...")
    time.sleep(1)
    print("GO!")


def ask_question(q):

    print("\n" + q["question"])

    for color, option in q["options"].items():
        print(f"{color}: {option}")

    countdown()

    start_time = time.time()

    while True:
        pressed = get_pressed_button()

        if pressed:
            reaction_time = time.time() - start_time
            light_led(pressed)

            correct = pressed == q["answer"]

            turn_off_leds()

            return correct, reaction_time