try:
    numerator = float(input("Enter the numerator: "))
    denominator = float(input("Enter the denominator: "))
    result = numerator / denominator
    print(f"{numerator} ÷ {denominator} = {result}")
except ValueError as e:
    print(f"Invalid number ({e}) — please enter numeric values.")
except ZeroDivisionError:
    print("Can't divide by zero — please try a non-zero denominator.")