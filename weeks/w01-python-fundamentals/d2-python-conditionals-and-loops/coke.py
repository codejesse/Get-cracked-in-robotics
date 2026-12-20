# Implement a program that prompts the user to insert a coin, one at a time, 
# each time informing the user of the amount due. Once the user has inputted 
# at least 50 cents, output how many cents in change the user is owed. 
# Assume that the user will only input integers, 
# and ignore any integer that isn’t an accepted denomination.


coke_price =  50
total_amount = 0


while total_amount < coke_price:
    print("Amount Due : ", coke_price - total_amount)

    insert = int(input("Insert Coin: "))

    if insert in [25, 10, 5] :
        total_amount += insert
print("Change owed:", total_amount -  coke_price)
    