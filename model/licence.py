import xml.etree.ElementTree as ET
from namespaces import NAMESPACES
from rdflib import RDF, RDFS, XSD, Graph, Literal, URIRef 
from .element import ManuscriptElement

class Licence(ManuscriptElement):
    def __init__(self, id: str, root: ET.Element=None, graph: Graph=None) -> None:
        super(Licence, self).__init__(id, graph)
        self.licence = ""
        self.uri = ""
        self.state = ""

        self.process_licence(root)
    
    def process_licence(self, licence: ET.ElementTree) -> None:
        self.licence = licence.findtext(".//cmdp:licence", namespaces=NAMESPACES) or ""
        self.uri = licence.findtext(".//cmdp:licenceUri", namespaces=NAMESPACES) or ""
        self.state = licence.findtext(".//cmdp:state", namespaces=NAMESPACES) or ""
    
    def generate_rdf(self, g: Graph) -> URIRef:
        licence_node = URIRef(f"{self.identifier}")
        node_type = URIRef(base=NAMESPACES["crm"], value="E17_Type_Assignment")
        g.add((licence_node, RDF.type, node_type))

        if self.licence:
            g.add((licence_node, RDFS.label, Literal(self.licence, datatype=XSD.string)))
        
        if self.uri:
            g.add((licence_node, RDFS.seeAlso, URIRef(self.uri)))
        
        if self.state:
            state_prop = URIRef(base=NAMESPACES["crm"], value="P2_has_type")
            state_literal = Literal(self.state, datatype=XSD.string)
            g.add((licence_node, state_prop, state_literal))
        
        return licence_node
