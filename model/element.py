import xml.etree.ElementTree as ET
from namespaces import NAMESPACES
from rdflib import Graph 

class ManuscriptElement:
    def __init__(self, identifier: str, rdf_graph: Graph):
        self.identifier = identifier
        self.rdf_graph = rdf_graph

    def get_XML_element(self,root: ET.Element, element_tag: str) -> ET.Element:
        return next(root.iterfind(element_tag, NAMESPACES), None)

    def get_XML_elements(self,root: ET.Element, element_tag: str) -> ET.Element:
        return list(root.iterfind(element_tag, NAMESPACES))
        