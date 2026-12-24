expression = input("Enter your expression : ")

clear_space = expression.replace(" ", "")

first_value  = float(clear_space[0])

second_value = float(clear_space[2])


operator = clear_space[1]

if operator == "+":
    print(first_value + second_value)

elif operator == "-":
    print(first_value - second_value)

elif operator == "*" :
    print(first_value * second_value)

elif operator == "/":
    print(first_value / second_value)