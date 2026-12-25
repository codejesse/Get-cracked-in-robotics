menu = {
    "Baja Taco": 4.25,
    "Burrito": 7.50,
    "Bowl": 8.50,
    "Nachos": 11.00,
    "Quesadilla": 8.50,
    "Super Burrito": 8.50,
    "Super Quesadilla": 9.50,
    "Taco": 3.00,
    "Tortilla Salad": 8.00
}


price = 0.0

while True:

    order = input("select your preferred meal : ").lower()

    if order == "control-d":
        break

    elif order.title() not in menu :
        #print("does not exists")
        continue

    else:
        item_name = order.title()
        #print(item_name)
        item_price = menu[item_name]
        #print(item_price)
        price = price + item_price

        print("$", f"{price:.2f}")



    

    
