import xml.etree.ElementTree as ET
from rdflib import Graph 

class ManuscriptElement:
    def __init__(self, identifier: str, rdf_graph: Graph = None) -> None:
        self.identifier = identifier
        self.rdf_graph = rdf_graph

    def generate_rdf(self, g: Graph) -> Graph:
        pass