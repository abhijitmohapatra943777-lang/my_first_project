# 25 Sticks Game
# User picks 1-4 sticks
# Computer picks 1-4 sticks
# Whoever takes the last stick loses

sticks = 25

print("===== 25 STICKS GAME =====")
print("There are 25 sticks.")
print("You can pick 1 to 4 sticks at a time.")
print("The player who picks the last stick LOSES.\n")

while sticks > 0:

    # User's turn
    print("Sticks remaining:", sticks)

    while True:
        user = int(input("Your turn - Pick 1 to 4 sticks: "))

        if 1 <= user <= 4 and user <= sticks:
            break
        else:
            print("Invalid choice! Pick between 1 and 4.")

    sticks -= user

    # Check if user took the last stick
    if sticks == 0:
        print("\nYou picked the last stick!")
        print("Computer WINS! 🎉")
        break

    # Computer's turn
    # Computer tries to leave 20, 15, 10, 5, 0 sticks
    computer = 5 - user

    # Safety check if fewer sticks remain
    if computer > sticks:
        computer = sticks

    print("Computer picks:", computer)

    sticks -= computer

    # Check if computer took the last stick
    if sticks == 0:
        print("\nComputer picked the last stick!")
        print("You WIN!")
        break

    print()