# 25 Sticks Game
# User picks 1-4 sticks
# Computer ALWAYS tries to win
# The player who picks the last stick loses

sticks = 25

print("================================")
print("       25 STICKS GAME")
print("================================")
print("Rules:")
print("1. There are 25 sticks.")
print("2. You can pick 1 to 4 sticks.")
print("3. Computer picks 1 to 4 sticks.")
print("4. Whoever picks the LAST stick loses.")
print("================================\n")

while sticks > 0:

    # USER TURN
    print("Sticks remaining:", sticks)

    while True:
        user = int(input("Your turn - Pick 1-4 sticks: "))

        if user >= 1 and user <= 4 and user <= sticks:
            break

        print("❌ Invalid choice! Pick between 1 and 4.")

    sticks = sticks - user

    # User took the last stick
    if sticks == 0:
        print("\nYou took the last stick!")
        print("💻 COMPUTER WINS! 🎉")
        break

    print("Sticks left:", sticks)

    # COMPUTER TURN
    computer = 5 - user

    # If computer needs more sticks than available
    if computer > sticks:
        computer = sticks

    print("Computer picks:", computer)

    sticks = sticks - computer

    # Computer took the last stick
    if sticks == 0:
        print("\nComputer took the last stick!")
        print("🎉 YOU WIN!")
        break

    print("Sticks left:", sticks)
    print("--------------------------------")