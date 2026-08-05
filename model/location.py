import xml.etree.ElementTree as ET
from model.element import ManuscriptElement
from namespaces import NAMESPACES
from rdflib import Graph, URIRef, Literal
from rdflib.namespace import RDF, RDFS, XSD

class Location(ManuscriptElement):

    def __init__(self, id: str, root: ET.Element=None, graph: Graph=None) -> None:
        super(Location, self).__init__(id, graph if graph else Graph())
        self.label = ""
        self.place_uris: list[str] = []
        self.is_lod = False #to know wether it will be loaded from external sources or linked through the manuscript directly

        if root:
            self.process_location(root)

    def process_location(self, location: ET.ElementTree) -> None:
        self.label = location.findtext(".//cmdp:origPlace", namespaces=NAMESPACES) or ""
        for place_uri in location.findall(".//cmdp:placeUri", namespaces=NAMESPACES):
            if place_uri.text:
                #In some files the uris are all in the same tag, separated by a semicolon (;)
                uris = [uri.strip() for uri in place_uri.text.split(";")]
                self.place_uris.extend(uris)
    
    def generate_rdf(self, g: Graph) -> Graph:
        location_node = URIRef(f"{self.identifier}")
        node_type = URIRef(base=NAMESPACES["crm"], value="E53_Place")
        g.add((location_node, RDF.type, node_type))

        if self.label:
            g.add((location_node, RDFS.label, Literal(self.label, datatype=XSD.string)))

        for place_uri in self.place_uris:
            g.add((location_node, RDFS.seeAlso, URIRef(place_uri)))
        
        return location_node


