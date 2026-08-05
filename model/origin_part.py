from rdflib import RDF, XSD, Graph, URIRef, Literal
import xml.etree.ElementTree as ET
from model.entities import Entities
from model.location import Location
from namespaces import NAMESPACES
from .element import ManuscriptElement

class OriginPart(ManuscriptElement):
    def __init__(self, id: str, element: ET.Element, graph: Graph) -> None:
        super(OriginPart, self).__init__(id, graph)
        self.orig_place: Location = None
        self.place_uri = ""
        self.orig_date = ""
        self.not_before = ""
        self.not_after = ""
        self.note = ""

        self.process_origin_part(element)
    
    def process_origin_part(self, origin_part_element: ET.Element) -> None:
        self.place_uri = origin_part_element.findtext(".//cmdp:placeUri", namespaces=NAMESPACES) or ""
        self.orig_date = origin_part_element.findtext(".//cmdp:origDate", namespaces=NAMESPACES) or ""
        self.not_before = origin_part_element.findtext(".//cmdp:notBefore", namespaces=NAMESPACES) or ""
        self.not_after = origin_part_element.findtext(".//cmdp:notAfter", namespaces=NAMESPACES) or ""
        self.note = origin_part_element.findtext(".//cmdp:note", namespaces=NAMESPACES) or ""

        orig_place = Entities().get_location(origin_part_element)
        if orig_place:
            self.orig_place = orig_place
        else:
            self.orig_place = Location(f"{self.identifier}-Place", origin_part_element, self.rdf_graph)
    
    def generate_rdf(self, g: Graph) -> Graph:
        origin_part_node = URIRef(f"{self.identifier}")
        node_type = URIRef(base=NAMESPACES["crm"], value="E65_Creation")
        g.add((origin_part_node, RDF.type, node_type))

        if self.orig_date:
            has_date = URIRef(base=NAMESPACES["crm"], value="P4_has_time-span")
            g.add((origin_part_node, has_date, Literal(self.orig_date, datatype=XSD.string)))

        if self.not_before:
            starts_after_the_end_of = URIRef(base=NAMESPACES["crm"], value="P183i_starts_after_the_end_of")
            g.add((origin_part_node, starts_after_the_end_of, Literal(self.not_before, datatype=XSD.string)))

        if self.not_after:
            ends_before_the_start_of = URIRef(base=NAMESPACES["crm"], value="P183_ends_before_the_start_of")
            g.add((origin_part_node, ends_before_the_start_of, Literal(self.not_after, datatype=XSD.string)))

        if self.note:
            has_note = URIRef(base=NAMESPACES["crm"], value="P3_has_note")
            g.add((origin_part_node, has_note, Literal(self.note, datatype=XSD.string)))

        if self.orig_place:
            place_node = URIRef(self.orig_place.identifier)
            took_place_at = URIRef(base=NAMESPACES["crm"], value="P7_took_place_at")
            g.add((origin_part_node, took_place_at, place_node))
            if not self.orig_place.is_lod:
                self.orig_place.generate_rdf(g)
            
        return origin_part_node
