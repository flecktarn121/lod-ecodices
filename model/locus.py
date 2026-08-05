import xml.etree.ElementTree as ET
from model.element import ManuscriptElement
from namespaces import NAMESPACES
from rdflib import Graph, URIRef, Literal
from rdflib.namespace import RDF, RDFS, XSD

class Locus(ManuscriptElement):
    def __init__(self, id: str, locusDesc: ET.Element, graph: Graph):
        super(Locus, self).__init__(id, graph)
        self.id = id
        self.rdf_graph = graph
        self.cardinality: str = ""
        self.value: str = ""
        self.process_locus(locusDesc)
    
    def process_locus(self, locusDesc: ET.Element) -> None:
        if 'to' in locusDesc.tag.lower():
            self.cardinality = "To"
        else:
            self.cardinality = "From"

        self.value = locusDesc.text
    
    def generate_rdf(self, g: Graph) -> URIRef:
        locus_node = URIRef(f"{self.id}-Locus{self.cardinality}")
        node_type = URIRef(base=NAMESPACES["crm"], value="E54_Dimension")
        g.add((locus_node, RDF.type, node_type))

        g.add((locus_node, RDFS.comment, Literal(self.cardinality.lower(), datatype=XSD.string)))

        has_value = URIRef(base=NAMESPACES["crm"], value="P90_has_value")
        g.add((locus_node, has_value, Literal(self.value, datatype=XSD.string)))

        return locus_node
        