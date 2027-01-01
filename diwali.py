import turtle
import random
import time

# Screen setup
screen = turtle.Screen()
screen.bgcolor("black")
screen.title("🪔 Happy Diwali 🪔")
screen.setup(width=900, height=600)
screen.tracer(0)

# Turtle for text
text = turtle.Turtle()
text.hideturtle()
text.penup()
text.color("orange")
text.goto(0, 180)

# Firework turtle
firework = turtle.Turtle()
firework.hideturtle()
firework.speed(0)
firework.penup()

# Diya turtle
diya = turtle.Turtle()
diya.hideturtle()
diya.speed(0)

# Draw diya
def draw_diya(x, y):
    diya.goto(x, y)
    diya.color("orange")
    diya.begin_fill()
    diya.setheading(0)
    diya.pendown()

    for _ in range(2):
        diya.forward(80)
        diya.left(60)
        diya.forward(30)
        diya.left(120)

    diya.end_fill()
    diya.penup()

    # Flame
    diya.goto(x + 40, y + 30)
    diya.color("yellow")
    diya.begin_fill()
    diya.setheading(90)
    diya.circle(12, 180)
    diya.left(90)
    diya.circle(12, 180)
    diya.end_fill()


# Draw fireworks
def firework_effect(x, y):
    colors = ["red", "yellow", "orange", "cyan", "magenta", "white"]

    for i in range(20):
        angle = i * 18
        distance = random.randint(50, 100)

        firework.goto(x, y)
        firework.setheading(angle)
        firework.color(random.choice(colors))
        firework.pendown()
        firework.forward(distance)
        firework.penup()

    screen.update()


# Main animation
for i in range(8):

    # Clear previous text
    text.clear()

    # Animated Happy Diwali text
    text.color(random.choice(
        ["red", "orange", "yellow", "cyan", "magenta"]
    ))

    text.write(
        "🪔 HAPPY DIWALI 🪔",
        align="center",
        font=("Arial", 40, "bold")
    )

    # Fireworks
    firework_effect(
        random.randint(-350, 350),
        random.randint(50, 250)
    )

    # Diyas
    draw_diya(-250, -200)
    draw_diya(170, -200)

    screen.update()
    time.sleep(0.7)

# Final message
text.clear()
text.goto(0, 150)
text.color("gold")

text.write(
    "🪔 HAPPY DIWALI 🪔",
    align="center",
    font=("Arial", 45, "bold")
)

text.goto(0, 80)
text.color("white")

text.write(
    "May your life be filled with Light, Happiness & Prosperity ✨",
    align="center",
    font=("Arial", 18, "normal")
)

screen.update()

turtle.done()