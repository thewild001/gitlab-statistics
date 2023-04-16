from abc import ABC, abstractmethod

class Repository(ABC):
    """
        Abstract class that defines the methods that can be used to access the data.
    """

    @abstractmethod
    def get_all(self):
        pass

    @abstractmethod
    def get_by_id(self, id):
        pass

    @abstractmethod
    def create(self, data):
        pass

    @abstractmethod
    def update(self, id, data):
        pass

    @abstractmethod
    def delete(self, id):
        pass


class ModelRepository(Repository):
    """
        A class that takes a model as an argument and handles all database operations for that model.
    """

    def __init__(self, model):
        self.model = model

    def get_all(self):
        return self.model.objects.all()

    def get_by_id(self, id):
        return self.model.objects.get(id=id)

    def create(self, data):
        instance = self.model(**data)
        instance.save()
        return instance

    def update(self, id, data):
        instance = self.get_by_id(id)
        for key, value in data.items():
            setattr(instance, key, value)
        instance.save()
        return instance

    def delete(self, id):
        instance = self.get_by_id(id)
        instance.delete()