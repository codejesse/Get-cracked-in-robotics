# Implement a program that prompts the user for a time and outputs whether it’s 
# breakfast time, lunch time, or dinner time. If it’s not time for a meal, don’t
# output anything at all. Assume that the user’s input will be formatted in 24-hour
# time as #:## or ##:##. And assume that each meal’s time range is inclusive.
# For instance, whether it’s 7:00, 7:01, 7:59, or 8:00, or anytime in between, 
# it’s time for breakfast.

# Structure your program per the below, wherein convert is a function 
# (that can be called by main) that converts time, a str in 24-hour format,
# to the corresponding number of hours as a float. For instance, given a time
# like "7:30" (i.e., 7 hours and 30 minutes), convert should return 7.5 
# (i.e., 7.5 hours).

def main():
    time = input("What time is it ? : ")
    current_time = convert(time)
    #print(current_time)
    

    if 7 <= current_time <= 8 : 
        print("Breakfast time")

    elif 12 <= current_time <= 13 :
        print("Lunch time")

    elif 18 <= current_time <= 19 :
            print("Dinner time")

    else:
         return
    


def convert(time):
    time_split = time.split(":")
    hour = float(time_split[0])
    minutes = int(time_split[1])
    minute_decimal = minutes/60
    meal_time = hour + minute_decimal
    return meal_time


if __name__ == "__main__":
    main()