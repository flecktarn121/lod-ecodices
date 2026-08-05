from rdflib import RDF, RDFS, XSD, Graph, URIRef, Literal
import xml.etree.ElementTree as ET
from model.person import Person
from model.entities import Entities
from model.hand_note import HandNote
from namespaces import NAMESPACES
from .element import ManuscriptElement

class Embellishment(ManuscriptElement):
    def __init__(self, id: str, element: ET.Element, graph: Graph) -> None:
        super(Embellishment, self).__init__(id, graph)
        self.author: Person = None
        self.author_name = ""
        self.author_type = ""
        self.author_status = ""

        self.process_embellishment(element)
    
    def process_embellishment(self, embellishment: ET.Element = None) -> None:
        self.author_name = embellishment.findtext(".//cmdp:name", namespaces=NAMESPACES) or ""
        self.author_type = embellishment.findtext(".//cmdp:personType", namespaces=NAMESPACES) or ""
        self.author_status = embellishment.findtext(".//cmdp:personStatus", namespaces=NAMESPACES) or ""
        
        author = Entities().get_person(embellishment)
        if author:
            self.author = author
        else:
            self.author = Person(self.identifier + "-author", embellishment, self.rdf_graph)
    
    def generate_rdf(self, g: Graph) -> URIRef:
        embellishment_node = URIRef(self.identifier)
        g.add((embellishment_node, RDF.type, URIRef(base=NAMESPACES["crm"], value="E65_Creation")))

        if self.author_type:
            has_type = URIRef(base=NAMESPACES["crm"], value="P2_has_type")
            
            g.add((embellishment_node, has_type, Literal(self.author_type, datatype=XSD.string)))

        if self.author_status:
            has_status = URIRef(base=NAMESPACES["bf"], value="status")
            g.add((embellishment_node, has_status, Literal(self.author_status, datatype=XSD.string)))

        if self.author_name:
            is_identified_by = URIRef(base=NAMESPACES["crm"], value="P1_is_identified_by")
            g.add((embellishment_node, is_identified_by, Literal(self.author_name, datatype=XSD.string)))

        if self.author:
            author_uri = URIRef(self.author.identifier)
            g.add((embellishment_node, URIRef(base=NAMESPACES["crm"], value="P14_carried_out_by"), author_uri))
            if not self.author.is_lod:
                self.author.generate_rdf(g)

        return embellishment_node