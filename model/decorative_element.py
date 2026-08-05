from rdflib import RDF, XSD, Graph, URIRef, Literal
import xml.etree.ElementTree as ET
from model.locus import Locus
from model.skosmos import Skosmos
from namespaces import NAMESPACES
from .element import ManuscriptElement

class DecorativeElement(ManuscriptElement):
    def __init__(self, id: str, element: ET.Element, graph: Graph) -> None:
        super(DecorativeElement, self).__init__(id, graph)
        self.type = ""
        self.locus_text = ""
        self.locus: list[Locus] = []

        self.process_decorative_element(element)
    
    def process_decorative_element(self, decorative_element: ET.Element = None) -> None:
        self.type = decorative_element.findtext(".//cmdp:decoType", namespaces=NAMESPACES) or ""
        self.locus_text = decorative_element.findtext(".//cmdp:locus", namespaces=NAMESPACES) or ""

        locus_from = decorative_element.find(".//cmdp:from", namespaces=NAMESPACES)
        if locus_from is not None:
            self.locus.append(Locus(self.identifier + "-locus_from", locus_from, self.rdf_graph))
        locus_to = decorative_element.find(".//cmdp:to", namespaces=NAMESPACES)
        if locus_to is not None:
            self.locus.append(Locus(self.identifier + "-locus_to", locus_to, self.rdf_graph))

    def generate_rdf(self, g: Graph) -> URIRef:
        decorative_element_node = URIRef(self.identifier)
        g.add((decorative_element_node, RDF.type, URIRef(base=NAMESPACES["crm"], value="E36_Visual_Item")))

        if self.type:
            has_type = URIRef(base=NAMESPACES["crm"], value="P2_has_type")
            type = Skosmos().get_concept('decoration' ,self.type.lower())
            if type:
                decorative_element_type_node = URIRef(type)
            else:
                decorative_element_type_node = Literal(self.type, datatype=XSD.string)
            g.add((decorative_element_node, has_type, decorative_element_type_node))

        if self.locus_text:
            locus_literal = Literal(self.locus_text, datatype=XSD.string)
            has_dimension = URIRef(base=NAMESPACES["crm"], value="P3_has_note")
            g.add((decorative_element_node, has_dimension, locus_literal))
        
        for locus in self.locus:
            g.add((decorative_element_node, URIRef(base=NAMESPACES["crm"], value="P43_has_dimension"), locus.generate_rdf(g)))

        return decorative_element_node