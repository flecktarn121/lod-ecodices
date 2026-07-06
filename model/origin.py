from rdflib import RDF, RDFS, XSD, Graph, URIRef, Literal
import xml.etree.ElementTree as ET
from model.origin_part import OriginPart
from namespaces import NAMESPACES
from .element import ManuscriptElement

class Origin(ManuscriptElement):
    def __init__(self, id: str, element: ET.Element, graph: Graph) -> None:
        super().__init__(id, graph)
        self.origin_parts: list[OriginPart] = []

        self.process_origin(element)
    
    def process_origin(self, origin_element: ET.Element) -> None:
        for origin_part_element in origin_element.findall(".//cmdp:Part", namespaces=NAMESPACES):
            origin_part = OriginPart(id=f"{self.identifier}_{len(self.origin_parts)}", element=origin_part_element, graph=self.rdf_graph)
            self.origin_parts.append(origin_part)
    
    def generate_rdf(self, g: Graph) -> Graph:
        origin_node = URIRef(f"{self.identifier}")
        node_type = URIRef(base=NAMESPACES["crm"], value="E12_Production")
        g.add((origin_node, RDF.type, node_type))

        for origin_part in self.origin_parts:
            consists_of = URIRef(base=NAMESPACES["crm"], value="P9_consists_of")
            g.add((origin_node, consists_of, origin_part.generate_rdf(g)))

        return origin_node
