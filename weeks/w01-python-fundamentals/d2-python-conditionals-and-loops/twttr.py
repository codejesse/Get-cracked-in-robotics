# Implement a program that prompts the user for a str of text and then outputs that same text but with 
# all vowels (A, E, I, O, and U) omitted, whether inputted in uppercase or lowercase.

text =  input("Enter text : ")

vowels = ["a", "e", "i", "o", "u", "A", "E", "I", "O", "U" ]



for char in text:
    if char in vowels:
        text = text.replace(char, "")

print(text)