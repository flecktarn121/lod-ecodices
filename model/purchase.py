import xml.etree.ElementTree as ET
from model.author import Author
from model.entities import Entities
from namespaces import NAMESPACES
from rdflib import Graph, URIRef, Literal
from rdflib.namespace import RDF, RDFS, XSD, DC
from .element import ManuscriptElement

class Acquisition(ManuscriptElement):
    def __init__(self, id: str, root: ET.Element=None, graph: Graph=None) -> None:
        super(Acquisition, self).__init__(id, graph)
        self.acquisition= ""
        self.uri = ""
        self.person: Author = None
        self.person_type = ""


        self.process_acquisition(root)
    
    def process_acquisition(self, acquisition: ET.ElementTree) -> None:
        self.acquisition= acquisition.findtext(".//cmdp:acquisition", namespaces=NAMESPACES) or ""
        self.uri = acquisition.findtext("cmdp:acquisitionUri", namespaces=NAMESPACES) or ""

        person_element = acquisition.find(".//cmdp:PersName", NAMESPACES)
        person = Entities().get_provenance(person_element) 
        if person: 
            self.person = person
        elif person_element is not None:
            self.person = Author(f'{self.identifier}-Person', person_element, self.rdf_graph)

        self.person_type = acquisition.findtext(".//cmdp:personType", namespaces=NAMESPACES) or ""

    def generate_rdf(self, g: Graph) -> Graph:
        acquisition_node = URIRef(f"{self.identifier}")
        node_type = URIRef(base=NAMESPACES["crm"], value="E8_Acquisition")
        g.add((acquisition_node, RDF.type, node_type))

        if self.acquisition:
            has_note = URIRef(base=NAMESPACES["crm"], value="P3_has_note")
            g.add((acquisition_node, has_note, Literal(self.acquisition, datatype=XSD.string)))
        
        if self.uri:
            g.add((acquisition_node, RDFS.seeAlso, URIRef(self.uri)))

        if self.person_type:
            g.add((acquisition_node, URIRef(base=NAMESPACES["crm"], value="P2_has_type"), Literal(self.person_type, datatype=XSD.string)))
        
        if self.person:
            person_uri = URIRef(self.person.identifier)
            g.add((acquisition_node, URIRef(base=NAMESPACES["crm"], value="P22_transferred_title_to"), person_uri))
            if not self.person.is_lod:
                self.person.generate_rdf(g)

        return acquisition_node