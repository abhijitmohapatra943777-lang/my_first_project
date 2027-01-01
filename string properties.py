s = "Python"
# s[0] = "J"          # TypeError: 'str' object does not support item assignment
s = "J" + s[1:]        # build a new string
print(s)               # Jython
print(len(s))          # 6
print("apple" < "banana")   # True
print(ord("a"), ord("A"))   # 97 65