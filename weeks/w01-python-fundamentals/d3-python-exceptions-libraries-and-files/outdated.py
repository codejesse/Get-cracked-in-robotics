months = [
    "January",
    "February",
    "March",
    "April",
    "May",
    "June",
    "July",
    "August",
    "September",
    "October",
    "November",
    "December"
]

user_date = input("Enter Date in month-day-year : ")
#print(user_date.split('/'))



# if user_date.split("/")[0].isnumeric() and int(user_date[0]) in range(1,13):
#     split_user_date = user_date.split('/')
#     month_index = int(user_date[0]) - 1
    
#     print(month_index)
#     user_month = months[month_index]
#     print(user_month)
#     print(split_user_date[2] + "-" +  split_user_date[0] + "-" + split_user_date[1])

# else:
#     date = user_date.split("/ ")
#     #print(date)
#     print(date[0])
  
   
#     if date[0].title() in months:
#         index_month = months.index(date[0].title())
#         #print(index_month)
#         #print(date)
#         print(date[2] + "-" + str(index_month + 1) +  "-" + date[1] )


if "/" in user_date:
    split_user_date  = user_date.split("/")

    month = int(split_user_date[0])
    day = int(split_user_date[1])
    year = int(split_user_date[2])

    print(f"{year:04}-{month:02}-{day:02}")

else:
    date = user_date.replace(",", "").split()

    if date[0].title() in months:
        month = months.index(date[0].title()) + 1
        day = int(date[1])
        year = int(date[2])

        print(f"{year:04}-{month:02}-{day:02}")