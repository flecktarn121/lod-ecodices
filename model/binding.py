from rdflib import RDF, RDFS, XSD, Graph, URIRef, Literal
import logging
import xml.etree.ElementTree as ET
from model.author import Author
from model.entities import Entities
from namespaces import NAMESPACES
from .element import ManuscriptElement

class Binding(ManuscriptElement):
    def __init__(self, id: str, element: ET.Element, graph: Graph) -> None:
        super().__init__(id, graph)
        self.person_name = ""
        self.person_type = ""
        self.author: Author = None
        self.not_before = ""
        self.not_after = ""
        self.date = ""

        self.process_binding_description(element)

    def process_binding_description(self, binding_description: ET.Element) -> None:
        self.person_name = binding_description.findtext(".//cmdp:name", namespaces=NAMESPACES) or ""
        self.person_type = binding_description.findtext(".//cmdp:personType", namespaces=NAMESPACES) or ""
        self.not_before = binding_description.findtext(".//cmdp:notBefore", namespaces=NAMESPACES) or ""
        self.not_after = binding_description.findtext(".//cmdp:notAfter", namespaces=NAMESPACES) or ""
        self.date = binding_description.findtext(".//cmdp:date", namespaces=NAMESPACES) or ""

        author_element = binding_description.find(".//cmdp:Person", namespaces=NAMESPACES)
        if author_element is not None:
            author = Entities().get_person(author_element)
            if author:
                self.author = author
            else:
                self.author = Author(f"{self.identifier}-author", author_element, self.rdf_graph)
    
    def generate_rdf(self, g: Graph) -> Graph:
        binding_node = URIRef(f"{self.identifier}")
        node_type = URIRef(base=NAMESPACES["crm"], value="E65_Creation")
        g.add((binding_node, RDF.type, node_type))

        if self.person_name:
            is_identified_by = URIRef(base=NAMESPACES["crm"], value="P1_is_identified_by")
            g.add((binding_node, is_identified_by, Literal(self.person_name, datatype=XSD.string)))

        if self.person_type:
            has_type = URIRef(base=NAMESPACES["bf"], value="role")
            g.add((binding_node, has_type, Literal(self.person_type, datatype=XSD.string)))

        if self.not_before:
            starts_after_the_end_of = URIRef(base=NAMESPACES["crm"], value="P183i_starts_after_the_end_of")
            g.add((binding_node, starts_after_the_end_of, Literal(self.not_before, datatype=XSD.string)))

        if self.not_after:
            ends_before_the_start_of = URIRef(base=NAMESPACES["crm"], value="P183_ends_before_the_start_of")
            g.add((binding_node, ends_before_the_start_of, Literal(self.not_after, datatype=XSD.string)))

        if self.date:
            has_date = URIRef(base=NAMESPACES["crm"], value="P4_has_time-span")
            g.add((binding_node, has_date, Literal(self.date, datatype=XSD.string)))
        
        if self.author:
            author_node = URIRef(self.author.identifier)
            created_by = URIRef(base=NAMESPACES["crm"], value="P14_carried_out_by")
            g.add((binding_node, created_by, author_node))
            if not self.author.is_lod:
                self.author.generate_rdf(g)
        
        return binding_node