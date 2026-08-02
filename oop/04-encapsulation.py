class Product:
    def __init__(self, name: str, price: float):
        self.name = name
        self.price = price

    @property
    def price(self) -> float:
        return self.__price
    
    @price.setter
    def price(self, value: float):
        if value > 0:
            self.__price = value
        else:
            raise ValueError("Price must be greater than 0")
    
    def apply_discount(self, discount: float):
        if discount >= 0 and discount <= 100:
            self.price = self.price * (1 - discount / 100)
        else:
            raise ValueError("Discount must be between 0 and 100")    

#p = Product("T-shirt", -20) # should raise an error and NOT create the product
#print(p.price)        # 20

# p.price = -5           # should raise an error and NOT change the price
#print(p.price)         # still 20

#p.price = 25
#print(p.price)         # 25

#p.apply_discount(10)   # if you implement it
#print(p.price)         # 22.5
