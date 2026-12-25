grocery_list = []

while True:

    add_item = input("Add grocery item : ").lower()

    if add_item == "control-d":
        break

    else: 
        grocery_list.append(add_item.title())
        print(add_item)

grocery_list.sort()

for item in grocery_list:


    print(grocery_list.count(item), item)

