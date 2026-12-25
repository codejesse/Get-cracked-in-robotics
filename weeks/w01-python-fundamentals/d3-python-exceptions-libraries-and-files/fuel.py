fuel_fraction = input("Enter fule guage fraction : ")

try:
    X = int(fuel_fraction[0])
    Y = int(fuel_fraction[2])

    percentage = (X/Y) * 100

    if percentage <= 1:
        print("Empty")

    elif percentage >= 99:
        print("Full")

    else:
        print('%',int(percentage))

except ValueError:
    print("Enter only integer values")

except ZeroDivisionError:
    print("Denominator should not be zero")