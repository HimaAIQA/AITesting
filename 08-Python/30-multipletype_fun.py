#function with no parameter and no argument
def greet():
    print("Hello")
greet() # uses default value

#function with with parameter and no return value
def greet(name):
    print("function with paramter and no return value" )
    print("Hello, " + name + "!")
greet("hima") # uses default value

#function with with no parameter and with return value
def greet():
      return("no parameter and with return value")

msg=greet() # uses default value
print(msg)

#function with with parameter and with return value
def sum1(a,b):
      return a + b

value=sum1(6,7) # uses default value
print(value)

