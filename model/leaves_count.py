from rdflib import RDF, RDFS, XSD, Graph, URIRef, Literal
import xml.etree.ElementTree as ET
from model.material import Material
from namespaces import NAMESPACES
from .element import ManuscriptElement

class LeavesCount(ManuscriptElement):
    def __init__(self, id: str, element: ET.Element, graph: Graph) -> None:
        super().__init__(id, graph)
        self.type = ""
        self.measure = ""
        self.process_leaves_count(element)
    
    def process_leaves_count(self, leaves_count: ET.Element = None) -> None:
        self.type = leaves_count.findtext(".//cmdp:type", namespaces=NAMESPACES) or ""
        self.measure = leaves_count.findtext(".//cmdp:measure", namespaces=NAMESPACES) or ""
    
    def generate_rdf(self, g: Graph) -> URIRef:
        leaves_count_node = URIRef(self.identifier)
        g.add((leaves_count_node, RDF.type, URIRef(NAMESPACES["crm"] + "E54_Dimension")))

        if self.type:
            has_type = URIRef(base=NAMESPACES["crm"], value="P91_has_unit")
            g.add((leaves_count_node, has_type, Literal(self.type, datatype=XSD.string)))
        
        if self.measure:
            measure_literal = Literal(self.measure, datatype=XSD.string)
            has_measure = URIRef(base=NAMESPACES["crm"], value="P90_has_value")
            g.add((leaves_count_node, has_measure, measure_literal))

        return leaves_count_node