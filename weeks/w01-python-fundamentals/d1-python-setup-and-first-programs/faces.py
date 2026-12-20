def convert(user_text):
    new_text = user_text.replace(":)", "🙂")
    final_text = new_text.replace(":(", "🙁")
    print(final_text)


def main():
    prompt = input("Enter user message : ")
    convert(prompt)

main()    