#Type conversion means changing a value from one data type to another.
birth_year=input('Enter your buirth year:')
age= 2026 - int(birth_year)
print(age)

#| Function | Converts to | Example |

#`int()`    | Integer      | `int("10")` → `10` |
# `float()` | Float        | `float("10")` → `10.0` |
# `str()`   | String       | `str(10)` → `"10"` |
# `bool()`  | Boolean      | `bool(1)` → `True` |
# `list()`  | List         | `list("ABC")` → `['A','B','C']` |
# `tuple()` | Tuple        | `tuple([1,2])` → `(1,2)` |
# `set()`   | Set          | `set([1,2,2])` → `{1,2}` |

# `float()`
x = "25"
y = float(x)
print(y)

# `str()`
age = 22
text = str(age)
print(text)
print(type(text))

# `bool()`
x = 8.8
print(bool(x))




