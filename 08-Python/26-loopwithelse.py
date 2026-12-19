for i in [2,4,6]:
    if i==5:
        break
else:
    print("Loop completed without finding 5")

    #loop else is executed only when the loop is not terminated by a break statement. In this case, since the loop is terminated by a break statement when i equals 5, the else block will not be executed.