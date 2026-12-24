# implement a program that prompts the user for the answer to the
# Great Question of Life, the Universe and Everything, outputting 
# Yes if the user inputs 42 or (case-insensitively) 
# forty-two or forty two. Otherwise output No

prompt =  input("What is the Answer to the Great Question of Life, the Universe, and Everything : ")

universal_question = prompt.lower()

if universal_question == "42":
    print("Yes")

elif universal_question == "forty-two":
    print("Yes")

elif universal_question == "forty two" :

    print("Yes")
else:
    print("No")