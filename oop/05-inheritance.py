class Vehicle:
    def __init__(self, brand: str, max_speed: int):
        self.brand = brand
        self.max_speed = max_speed
        self.current_speed = 0
    
    def accelerate(self, increment: int):
        self.current_speed += increment
        print(f"The vehicle accelerates to {self.current_speed} km/h")

    def describe(self):
        print(f"Brand: {self.brand}, Max speed: {self.max_speed} km/h")

class Car(Vehicle):
    def __init__(self, brand:str, max_speed:int, num_doors:int):
        super().__init__(brand, max_speed)
        self.num_doors = num_doors

    def honk(self):
        print("¡Beep beep!")

class Motorcycle(Vehicle):
    def __init__(self, brand:str, max_speed:int, has_sidecar:bool):
        super().__init__(brand, max_speed)
        self.has_sidecar = has_sidecar

    def do_a_wheelie(self):
        print("¡Haciendo caballito!")
    
    def accelerate(self, increment: int):
        super().accelerate(increment * 2)

car1 = Car("Toyota", 180, 4)
motorcycle1 = Motorcycle("Yamaha", 200, False)

car1.describe()       # Brand: Toyota, Max speed: 180 km/h
car1.accelerate(30)       # The vehicle accelerates to 30 km/h
car1.honk()     # ¡Beep beep!

motorcycle1.describe()         # Brand: Yamaha, Max speed: 200 km/h
motorcycle1.accelerate(30)        # (if you did the extra: accelerate the double, osea a 60 km/h)
motorcycle1.do_a_wheelie()

print(isinstance(car1, Vehicle))  # True
print(isinstance(motorcycle1, Car))       # False