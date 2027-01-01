# 25 Sticks Game
# Last stick = WIN

import random

sticks = 25

print("================================")
print("       25 STICKS GAME")
print("================================")
print("There are 25 sticks.")
print("You can pick 1 to 4 sticks.")
print("Whoever picks the LAST stick WINS!")
print("================================\n")

while sticks > 0:

    # USER TURN
    print("Sticks remaining:", sticks)

    while True:
        user = int(input("Your turn - Pick 1 to 4 sticks: "))

        if 1 <= user <= 4 and user <= sticks:
            break

        print("❌ Invalid choice! Pick 1 to 4.")

    sticks -= user

    print("You picked:", user)

    # User takes last stick
    if sticks == 0:
        print("\n🎉 YOU PICKED THE LAST STICK!")
        print("🏆 YOU WIN!")
        break

    # COMPUTER TURN
    computer = random.randint(1, min(4, sticks))

    print("Computer picks:", computer)

    sticks -= computer

    # Computer takes last stick
    if sticks == 0:
        print("\n💻 COMPUTER PICKED THE LAST STICK!")
        print("💻 COMPUTER WINS!")
        break

    print("Sticks remaining:", sticks)
    print("----------------------------")