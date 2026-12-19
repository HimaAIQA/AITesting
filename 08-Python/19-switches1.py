day=int(input("enter day from 1 to 7"))

match day:
    case 1:
        print("Monday")
    case 2:
        print("Tuesday")
    case 3:
        print("Wednesday")
    case 4:
        print("Thursday")
    case 5:
        print("Friday")
    case 6:
        print("Saturday")
    case 7:
        print("Sunday")
    case _:
        print("Invalid day")

        #_ is a wildcard pattern that matches any value. It is used as a catch-all case when none of the other cases match. In this example, if the user enters a number that is not between 1 and 7, the program will print "Invalid day".