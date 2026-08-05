from rdflib import RDF, XSD, Graph, URIRef, Literal
import xml.etree.ElementTree as ET
from model.decorative_element import DecorativeElement
from model.embellishment import Embellishment
from namespaces import NAMESPACES
from .element import ManuscriptElement

class Decoration(ManuscriptElement):
    def __init__(self, id: str, element: ET.Element, graph: Graph) -> None:
        super(Decoration, self).__init__(id, graph)
        self.note = ""
        self.decorative_elements: list[DecorativeElement] = []
        self.embellishments: list[Embellishment] = []

        self.process_decoration(element)
    
    def process_decoration(self, decoration: ET.Element = None) -> None:
        self.note = decoration.findtext(".//cmdp:decoNote", namespaces=NAMESPACES) or ""

        for decorative_element in decoration.findall(".//cmdp:DecoElement", namespaces=NAMESPACES):
            self.decorative_elements.append(DecorativeElement(self.identifier + f"-decorative_element{len(self.decorative_elements)+1}", decorative_element, self.rdf_graph))
    
        for embellishment in decoration.findall(".//cmdp:Person", namespaces=NAMESPACES):
            self.embellishments.append(Embellishment(self.identifier + f"-embellishment{len(self.embellishments)+1}", embellishment, self.rdf_graph))

    def generate_rdf(self, g: Graph) -> URIRef:
        decoration_node = URIRef(self.identifier)
        g.add((decoration_node, RDF.type, URIRef(base=NAMESPACES["crm"], value="E36_Visual_Item")))

        if self.note:
            note_literal = Literal(self.note, datatype=XSD.string)
            has_note = URIRef(base=NAMESPACES["crm"], value="P3_has_note")
            g.add((decoration_node, has_note, note_literal))

        for decorative_element in self.decorative_elements:
            g.add((decoration_node, URIRef(base=NAMESPACES["crm"], value="P106_is_composed_of"), decorative_element.generate_rdf(g)))
       
        for embellishment in self.embellishments:
            g.add((decoration_node, URIRef(base=NAMESPACES["crm"], value="P94i_was_created_by"), embellishment.generate_rdf(g))) 

        return decoration_node
