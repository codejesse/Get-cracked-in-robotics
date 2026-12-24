def main():
    plate = input("Plate: ")

    if is_valid(plate):
        print("Valid")
    else:
        print("Invalid")


def is_valid(s):

    # Check length
    if len(s) < 2 or len(s) > 6:
        return False

    # First two characters must be letters
    if not s[0:2].isalpha():
        return False

    # Check that all characters are letters or numbers
    if not s.isalnum():
        return False

    # Check that numbers only appear at the end
    number_started = False

    for char in s:
        if char.isdigit():
            if not number_started:
                if char == "0":
                    return False
                number_started = True
        elif number_started:
            return False

    return True


main()