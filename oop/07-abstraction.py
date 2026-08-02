from abc import ABC, abstractmethod

class Repository(ABC):
    def __init__(self):
        self.operations_count = 0
    @abstractmethod
    def save(self, id: any, data: any):
        pass

    @abstractmethod
    def get(self, id: any):
        pass

    def increment_operations_count(self):
        self.operations_count += 1

class MemoryRepository(Repository):
    def __init__(self):
        self.data = {}
        super().__init__()
    
    def save(self, id: str, data: dict[any, any]):
        self.data[id] = data
        self.increment_operations_count()
    
    def get(self, id: any):
        if not id in self.data:
            raise ValueError(f"Item with id {id} not found")
        return self.data[id]

class FileRepository(Repository):
    def __init__(self):
        super().__init__()
    
    def save(self, id: str, data: dict[any, any]):
        print(f"Saving item with id {id} and data {data}")
        self.increment_operations_count()
    
    def get(self, id: any):
        print(f"Getting item with id {id}")
        return None

#r = Repository()
repo1 = MemoryRepository()
repo1.save("user1", {"nombre": "Ana"})
print(repo1.get("user1"))

# repo2 = FileRepository()
# repo2.save("user2", {"nombre": "Juan"})
# print(repo2.get("user2"))