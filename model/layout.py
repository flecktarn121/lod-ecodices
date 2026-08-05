from rdflib import RDF, RDFS, XSD, Graph, URIRef, Literal
import xml.etree.ElementTree as ET
from model.person import Person
from model.entities import Entities
from model.page_dimensions import PageDimension
from namespaces import NAMESPACES
from .element import ManuscriptElement

class Layout(ManuscriptElement):
    def __init__(self, identifier: str, element: ET.Element, rdf_graph: Graph):
        super(Layout, self).__init__(identifier, rdf_graph)
        self.columns = ""
        self.lines = ""
        self.height: PageDimension = None
        self.width: PageDimension = None

        self.process_layout(element)
    
    def process_layout(self, layout: ET.Element) -> None:
        self.columns = layout.findtext(".//cmdp:columns", namespaces=NAMESPACES) or ""
        self.lines = layout.findtext(".//cmdp:writtenLines", namespaces=NAMESPACES) or ""
        height = layout.find(".//cmdp:height", namespaces=NAMESPACES)
        if height is not None:
            self.height = PageDimension(self.identifier + "-height", height, self.rdf_graph)

        width = layout.find(".//cmdp:width", namespaces=NAMESPACES) 
        if width is not None:
            self.width = PageDimension(self.identifier + "-width", width, self.rdf_graph)

    def generate_rdf(self, g: Graph) -> Graph:
        layout_node = URIRef(f"{self.identifier}")
        node_type = URIRef(base=NAMESPACES["tex"], value="TX4_Writing_Field")
        g.add((layout_node, RDF.type, node_type))

        if self.columns:
            has_columns = URIRef(base=NAMESPACES["crm"], value="P3_has_note")
            g.add((layout_node, has_columns, Literal(self.columns, datatype=XSD.string)))
        
        if self.lines:
            g.add((layout_node, RDFS.comment, Literal(self.lines, datatype=XSD.string)))
        
        if self.height:
            has_dimension = URIRef(base=NAMESPACES["crm"], value="P40_observed_dimension")
            g.add((layout_node, has_dimension, URIRef(self.height.generate_rdf(g))))
        
        if self.width:
            has_dimension = URIRef(base=NAMESPACES["crm"], value="P40_observed_dimension")
            g.add((layout_node, has_dimension, URIRef(self.width.generate_rdf(g))))
        
        return layout_node