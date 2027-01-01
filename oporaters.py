# Python Operators - Single Program
#An operator is a symbol or keyword that tells Python to perform an operation on values.

a = 10
b = 3

print("===== 1. Arithmetic Operators =====")
print("a + b =", a + b)     # Addition
print("a - b =", a - b)     # Subtraction
print("a * b =", a * b)     # Multiplication
print("a / b =", a / b)     # Division
print("a // b =", a // b)   # Floor division
print("a % b =", a % b)     # Modulus
print("a ** b =", a ** b)   # Exponentiation


print("\n===== 2. Comparison Operators =====")
print("a == b :", a == b)   # Equal
print("a != b :", a != b)   # Not equal
print("a > b  :", a > b)    # Greater than
print("a < b  :", a < b)    # Less than
print("a >= b :", a >= b)   # Greater/equal
print("a <= b :", a <= b)   # Less/equal


print("\n===== 3. Assignment Operators =====")
x = 10
print("x =", x)

x += 5
print("x += 5 :", x)

x -= 2
print("x -= 2 :", x)

x *= 3
print("x *= 3 :", x)

x /= 2
print("x /= 2 :", x)


print("\n===== 4. Logical Operators =====")
age = 22
marks = 80

print("age > 18 and marks > 50 :", age > 18 and marks > 50)
print("age < 18 or marks > 50  :", age < 18 or marks > 50)
print("not(age > 18)           :", not(age > 18))


print("\n===== 5. Membership Operators =====")
name = "Abhijit"

print("'A' in name     :", 'A' in name)
print("'z' in name     :", 'z' in name)
print("'z' not in name :", 'z' not in name)


print("\n===== 6. Identity Operators =====")
p = [1, 2, 3]
q = p
r = [1, 2, 3]

print("p is q     :", p is q)
print("p is r     :", p is r)
print("p is not r :", p is not r)


print("\n===== 7. Bitwise Operators =====")
m = 5
n = 3

print("m & n =", m & n)    # AND
print("m | n =", m | n)    # OR
print("m ^ n =", m ^ n)    # XOR
print("~m    =", ~m)       # NOT
print("m << 1 =", m << 1)  # Left shift
print("m >> 1 =", m >> 1)  # Right shift


print("\n===== 8. Star (*) Operations =====")

# Multiplication
print("a * b =", a * b)

# Exponentiation
print("a ** b =", a ** b)

# Repeating a string or list
print("'*' * 5 =", '*' * 5)
print("[1, 2] * 3 =", [1, 2] * 3)

# Augmented assignment
value = 4
value *= 3
print("value *= 3 =", value)

value = 2
value **= 4
print("value **= 4 =", value)

# Variable number of positional arguments

def add(*numbers):
    return sum(numbers)

print("add(*[1, 2, 3]) =", add(*[1, 2, 3]))

# Variable number of keyword arguments

def show_info(**details):
    print("show_info(**details) =", details)

show_info(name="Abhijit", age=22)

# Unpacking values
first, *middle, last = [10, 20, 30, 40, 50]
print("first, *middle, last =", first, middle, last)

# Combining sequences
numbers = [1, 2, 3]
combined = [0, *numbers, 4]
print("[0, *numbers, 4] =", combined)

# Merging dictionaries
first_dict = {"a": 1, "b": 2}
second_dict = {"b": 20, "c": 3}
merged = {**first_dict, **second_dict}
print("{**first_dict, **second_dict} =", merged)

# Keyword-only argument separator

def divide(a, b, *, round_result=False):
    result = a / b
    return round(result) if round_result else result

print("divide(7, 2) =", divide(7, 2))
print("divide(7, 2, round_result=True) =", divide(7, 2, round_result=True))