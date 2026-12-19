def outerfunction():
    Outvar=30
    print("In outer"+str(Outvar)) 
    def innerfunction():
            innervar=20
            print("In inner"+str(innervar))  


outerfunction()


