import os


from rdflib import Graph, Literal
from rdflib.plugins.sparql import prepareQuery

from model.vocabulary import Vocabulary
from namespaces import NAMESPACES

VOCABULARIES = {
    "decoration": "skosmos/ecodices-decoration.ttl",
    "genre": "skosmos/ecodices-genre.ttl",
    "hand": "skosmos/ecodices-hand.ttl",
    "language": "skosmos/ecodices-language.ttl",
    "material": "skosmos/ecodices-material.ttl",
    "musicnotation": "skosmos/ecodices-musicnotation.ttl",
    "objectdescription": "skosmos/ecodices-objectdescription.ttl",
    "repository": "skosmos/ecodices-repository.ttl",
    "settlement": "skosmos/ecodices-settlement.ttl"
}

class SingletonMeta(type):
    """
    The Singleton class can be implemented in different ways in Python. Some
    possible methods include: base class, decorator, metaclass. We will use the
    metaclass because it is best suited for this purpose.
    """

    _instances = {}

    def __call__(cls, *args, **kwargs):
        """
        Possible changes to the value of the `__init__` argument do not affect
        the returned instance.
        """
        if cls not in cls._instances:
            instance = super().__call__(*args, **kwargs)
            cls._instances[cls] = instance
        return cls._instances[cls]

class Skosmos(metaclass=SingletonMeta):
    def __init__(self):
        self.vocabularies: dict[str, Vocabulary] = {}

        for id, filename in VOCABULARIES.items():
            self.vocabularies[id] = Vocabulary(filename)
    
    def get_concept(self, vocabulary_id: str, label: str) -> str|None:
        if vocabulary_id in self.vocabularies:
            return self.vocabularies[vocabulary_id].get_concept(label)
        else:
            return None
    