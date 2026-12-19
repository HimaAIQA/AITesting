point=(0,20)
match point:

    case (0,0):
        print("Origin")
    case (0,y):
        print(f"Y={y} axis")
    case (x,0):
        print(f"X={x} axis")
    case (x,y):
        print(f"X={x}, Y={y}")
    case _:
        print("Point is not on any axis")

       #Default case _is not mandatory