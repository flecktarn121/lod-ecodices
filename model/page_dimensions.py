from rdflib import RDF, RDFS, XSD, Graph, URIRef, Literal
import xml.etree.ElementTree as ET
from model.leaves_count import LeavesCount
from model.material import Material
from namespaces import NAMESPACES
from .element import ManuscriptElement

class PageDimension(ManuscriptElement):
    def __init__(self, id: str, element: ET.Element, graph: Graph) -> None:
        super().__init__(id, graph)
        self.value= ""
        self.label = ""
        self.process_page_dimensions(element)
    
    def process_page_dimensions(self, page_dimensions: ET.Element = None) -> None:
        if 'height' in page_dimensions.tag:
            self.label = "height"
        else:
            self.label = "width"
        value = page_dimensions.text
        if value:
            try:
                self.value = int(''.join(filter(str.isdigit, value)))
            except ValueError:
                self.value = value

    def generate_rdf(self, g: Graph) -> URIRef:
        page_dimension_node = URIRef(self.identifier)
        g.add((page_dimension_node, RDF.type, URIRef(base=NAMESPACES["crm"], value="E54_Dimension")))

        if self.label:
            g.add((page_dimension_node, RDFS.label, Literal(self.label)))
        
        if self.value:
            has_value = URIRef(base=NAMESPACES["crm"], value="P90_has_value")
            g.add((page_dimension_node, has_value, Literal(self.value, datatype=XSD.string)))
        
        unit = URIRef(base=NAMESPACES["crm"], value="P91_has_unit")
        g.add((page_dimension_node, unit, Literal("mm", datatype=XSD.string)))

        return page_dimension_node