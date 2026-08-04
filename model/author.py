import xml.etree.ElementTree as ET
from namespaces import NAMESPACES
from rdflib import RDF, RDFS, XSD, Graph, Literal, URIRef 
from .element import ManuscriptElement

class Author(ManuscriptElement):

    def __init__(self, id: str, root: ET.Element=None, graph: Graph=None) -> None:
        super(Author, self).__init__(f'{id}', graph)
        self.name = ""
        self.uris = []
        self.is_lod = False #to know wether it will be loaded from external sources or linked through the manuscript directly

        if root:
            self.processAuthor(root)
    
    def processAuthor(self, author: ET.ElementTree) -> None:
        self.name = author.findtext(".//cmdp:author", namespaces=NAMESPACES) or ""
        if not self.name:
            self.name = author.findtext(".//cmdp:name", namespaces=NAMESPACES) or ""
        if not self.name:
            self.name = author.findtext(".//cmdp:persName", namespaces=NAMESPACES) or ""
        if not self.name:
            self.name = author.findtext(".//cmdp:translator", namespaces=NAMESPACES) or ""

        for name_uri in author.findall(".//cmdp:uri", NAMESPACES):
            self.uris.append(name_uri.text)
        
        for name_uri in author.findall(".//cmdp:personUri", NAMESPACES):
            self.uris.append(name_uri.text)

    def generate_rdf(self, g: Graph) -> URIRef:
        author_node = URIRef(f"{self.identifier}")
        node_type = URIRef(base=NAMESPACES["crm"], value="E21_Person")
        g.add((author_node, RDF.type, node_type))

        if self.name:
            g.add((author_node, RDFS.label, Literal(self.name, datatype=XSD.string)))

        for uri in self.uris:
            if 'isni' in uri.lower():
                isni = uri.lower().replace("isni:", "").replace(" ", "").strip()
                g.add((author_node, RDFS.seeAlso, URIRef(base=NAMESPACES["isni"], value=isni)))
            else:
                g.add((author_node, RDFS.seeAlso, URIRef(uri)))

        return author_node