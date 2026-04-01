#main.py
from game import ask_question, questions

score = 0
total_time = 0

for q in questions:

    correct, reaction_time = ask_question(q)

    if correct:
        print("Correct!")
        score += 1
    else:
        print("Wrong!")

    total_time += reaction_time

print("\nFinal Score:", score)
print("Total Time:", round(total_time, 2))