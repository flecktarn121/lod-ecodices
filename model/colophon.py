from rdflib import RDF, XSD, Graph, URIRef, Literal
import xml.etree.ElementTree as ET
from model.colophon_creation import ColophonCreation
from model.locus import Locus
from namespaces import NAMESPACES
from .element import ManuscriptElement

class Colophon(ManuscriptElement):
    def __init__(self, id: str, root: ET.Element=None, graph: Graph=None) -> None:
        super(Colophon, self).__init__(f'{id}', graph)
        self.dimensions: list[Locus] = []
        self.col_text = ""
        self.creations: list[ColophonCreation] = []

        self.processColophon(root)
    
    def processColophon(self, colophon: ET.ElementTree) -> None:
        locus_from = colophon.find(".//cmdp:locusFrom", namespaces=NAMESPACES)
        locus_to = colophon.find(".//cmdp:locusTo", namespaces=NAMESPACES)
        if locus_from is not None: 
            self.dimensions.append(Locus(self.identifier, locus_from, self.rdf_graph))
        if locus_to is not None:
            self.dimensions.append(Locus(self.identifier, locus_to, self.rdf_graph))
        
        col_text = colophon.findtext(".//cmdp:colText", namespaces=NAMESPACES)
        self.col_text = (col_text or "") if col_text else ""

        for index, creation_element in enumerate(colophon.findall(".//cmdp:Person", namespaces=NAMESPACES), start=1):
            suffix = "-creation" if index == 1 else f"-creation_{index}"
            self.creations.append(ColophonCreation(f"{self.identifier}{suffix}", creation_element, self.rdf_graph))

    def generate_rdf(self, g: Graph) -> Graph:
        colophon_node = URIRef(f"{self.identifier}")
        node_type = URIRef(base=NAMESPACES["lrm"], value="F12_Nomen")
        g.add((colophon_node, RDF.type, node_type))

        for dimension in self.dimensions:
            g.add((colophon_node, URIRef(base=NAMESPACES["crm"], value="P43_has_dimension"), dimension.generate_rdf(g)))
        
        if self.col_text:
            has_note = URIRef(base=NAMESPACES["crm"], value="P3_has_note")
            g.add((colophon_node, has_note, Literal(self.col_text, datatype=XSD.string)))
        
        for creation in self.creations:
            g.add((colophon_node, URIRef(base=NAMESPACES["crm"], value="P94i_was_created_by"), creation.generate_rdf(g)))

        return colophon_node