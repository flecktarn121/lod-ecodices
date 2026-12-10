from rdflib import RDF, XSD, Graph, URIRef, Literal
import xml.etree.ElementTree as ET
from model.person import Person
from model.entities import Entities
from namespaces import NAMESPACES
from .element import ManuscriptElement

class HandNoteCreation(ManuscriptElement):
    def __init__(self, id: str, element: ET.Element, graph: Graph) -> None:
        super(HandNoteCreation, self).__init__(id, graph)
        self.author: Person = None
        self.author_name = ""
        self.author_type = ""
        self.author_status = ""

        self.process_hand_note_creation(element)

    def process_hand_note_creation(self, person: ET.Element = None) -> None:
        self.author_name = person.findtext(".//cmdp:name", namespaces=NAMESPACES) or ""
        self.author_type = person.findtext(".//cmdp:personType", namespaces=NAMESPACES) or ""
        self.author_status = person.findtext(".//cmdp:personStatus", namespaces=NAMESPACES) or ""

        # LOD: reuse the person if its URI is already registered, otherwise create a new node
        author = Entities().get_person(person)
        if author:
            self.author = author
        else:
            self.author = Person(self.identifier + "-author", person, self.rdf_graph)

    def generate_rdf(self, g: Graph) -> URIRef:
        creation_node = URIRef(self.identifier)
        g.add((creation_node, RDF.type, URIRef(base=NAMESPACES["crm"], value="E65_Creation")))

        if self.author_type:
            has_type = URIRef(base=NAMESPACES["crm"], value="P2_has_type")
            g.add((creation_node, has_type, Literal(self.author_type, datatype=XSD.string)))

        if self.author_status:
            has_status = URIRef(base=NAMESPACES["bf"], value="status")
            g.add((creation_node, has_status, Literal(self.author_status, datatype=XSD.string)))

        if self.author_name:
            is_identified_by = URIRef(base=NAMESPACES["crm"], value="P1_is_identified_by")
            g.add((creation_node, is_identified_by, Literal(self.author_name, datatype=XSD.string)))

        if self.author:
            author_uri = URIRef(self.author.identifier)
            g.add((creation_node, URIRef(base=NAMESPACES["crm"], value="P14_carried_out_by"), author_uri))
            if not self.author.is_lod:
                self.author.generate_rdf(g)

        return creation_node
