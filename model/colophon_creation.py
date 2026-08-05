import xml.etree.ElementTree as ET
from model.person import Person
from model.element import ManuscriptElement
from model.entities import Entities
from namespaces import NAMESPACES
from rdflib import Graph, URIRef, Literal
from rdflib.namespace import RDF, XSD

class ColophonCreation(ManuscriptElement):
    def __init__(self, id: str, element: ET.Element, graph: Graph) -> None:
        super(ColophonCreation, self).__init__(id, graph)
        self.person_type = ""
        self.person_status = ""
        self.author: Person = None

        self.process_colophon_creation(element)
    
    def process_colophon_creation(self, colophon_creation: ET.Element) -> None:
        self.person_type = colophon_creation.findtext(".//cmdp:personType", namespaces=NAMESPACES) or ""
        self.person_status = colophon_creation.findtext(".//cmdp:personStatus", namespaces=NAMESPACES) or ""

        author = Entities().get_person(colophon_creation)
        if author is None:
            author = Person(f"{self.identifier}-author", colophon_creation, self.rdf_graph)
        self.author = author

    def generate_rdf(self, g: Graph) -> URIRef:
        creation_node = URIRef(f"{self.identifier}")
        node_type = URIRef(base=NAMESPACES["crm"], value="E65_Creation")
        g.add((creation_node, RDF.type, node_type))

        if self.person_type:
            has_type = URIRef(base=NAMESPACES["bf"], value="role")
            g.add((creation_node, has_type, Literal(self.person_type, datatype=XSD.string)))

        if self.person_status:
            has_status = URIRef(base=NAMESPACES["crm"], value="P2_has_type")
            g.add((creation_node, has_status, Literal(self.person_status, datatype=XSD.string)))
        
        if self.author:
            author_node = URIRef(self.author.identifier)
            created_by = URIRef(base=NAMESPACES["crm"], value="P14_carried_out_by")
            g.add((creation_node, created_by, author_node))
            if not self.author.is_lod:
                self.author.generate_rdf(g)

        return creation_node