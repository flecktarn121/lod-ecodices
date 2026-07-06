
import xml.etree.ElementTree as ET
from namespaces import NAMESPACES
from rdflib import RDF, RDFS, XSD, Graph, Literal, URIRef 
from .element import ManuscriptElement

class Actor(ManuscriptElement):

    def __init__(self, id: str, root: ET.Element=None, graph: Graph=None) -> None:
        super(Actor, self).__init__(f'{id}', graph)
        self.name = ""
        self.uris = []
        self.is_lod = False #to know wether it will be loaded from external sources or linked through the manuscript directly

        if root:
            self.processActor(root)
    
    def processActor(self, actor: ET.ElementTree) -> None:
        self.name = actor.findtext(".//cmdp:persName", namespaces=NAMESPACES) or ""

        for name_uri in actor.findall(".//cmdp:uri", NAMESPACES):
            self.uris.append(name_uri.text)
        
        for name_uri in actor.findall(".//cmdp:personUri", NAMESPACES):
            self.uris.append(name_uri.text)

    def generate_rdf(self, g: Graph) -> URIRef:
        actor_node = URIRef(f"{self.identifier}")
        node_type = URIRef(base=NAMESPACES["crm"], value="E39_Actor")
        g.add((actor_node, RDF.type, node_type))

        if self.name:
            g.add((actor_node, RDFS.label, Literal(self.name, datatype=XSD.string)))

        for uri in self.uris:
            if 'isni' in uri.lower():
                isni = uri.lower().replace("isni:", "").replace(" ", "").strip()
                g.add((actor_node, RDFS.seeAlso, URIRef(base=NAMESPACES["isni"], value=isni)))
            else:
                g.add((actor_node, RDFS.seeAlso, URIRef(uri)))

        return actor_node