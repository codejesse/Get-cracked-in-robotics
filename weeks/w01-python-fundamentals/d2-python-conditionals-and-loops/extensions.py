# implement a program that prompts the user for the name of a file 
# and then outputs that file’s media type if the file’s name ends,
# case-insensitively, in any of these suffixes:
# .gif.jpg.jpeg.png.pdf.txt.zip


file_name= input("File name : ").lower()

# print(file_name)

stripped = file_name.split(".")[1]

# print(stripped)

if stripped ==  "gif":
    print("image/gif")

elif stripped == "jpg" :
    print("image/jpg")

elif stripped == "jpeg" :
    print("image/jpeg")

elif stripped == "png" :
    print("image/png")

elif stripped == "pdf" :
    print("doc/pdf")

elif stripped == "txt" :
    print("doc/txt")

elif stripped == "zip" :
    print("compressed/zip")

else:
    print("application/octet-stream")