try:
    with open("../data/missing.txt", "r") as f:
        print(f.read())
except FileNotFoundError:
    print('Error: "missing.txt" was not found. Please check the file path and try again.')