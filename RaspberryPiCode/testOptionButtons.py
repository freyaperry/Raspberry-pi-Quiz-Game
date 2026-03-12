from gpiozero import *
l1 = LED(15)//config buttons and leds
b1 = Button(14)
l2 = LED(23)
b2 = Button(18)
l3 = LED(25)
b3 = Button(24)
l4 = LED(7)
b4 = Button(8)

leds = [l1,l2,l3,l4]//add objects to leds/buttons arrays
buttons = [b1,b2,b3,b4]

while True://select button to test, toggle its led
    i = input("Which button?: ")
    a = int(i)
    leds[a-1].wait_for_press()
    buttons[a-1].toggle()
