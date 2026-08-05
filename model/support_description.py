from rdflib import RDF, RDFS, XSD, Graph, URIRef, Literal
import xml.etree.ElementTree as ET
from model.leaves_count import LeavesCount
from model.material import Material
from model.page_dimensions import PageDimension
from namespaces import NAMESPACES
from .element import ManuscriptElement

class SupportDescription(ManuscriptElement):
    
    def __init__(self, id: str, element: ET.Element, graph: Graph) -> None:
        super(SupportDescription, self).__init__(id, graph)
        self.condition = ""
        self.foliation = ""
        self.material: Material = None
        self.leaves_count: LeavesCount = None
        self.page_dimensions: list[PageDimension] = []
        self.process_support_description(element)
    
    def process_support_description(self, support_description: ET.Element = None) -> None:
        self.condition = support_description.findtext(".//cmdp:condition", namespaces=NAMESPACES) or ""
        self.foliation = support_description.findtext(".//cmdp:foliation", namespaces=NAMESPACES) or ""

        material = support_description.find(".//cmdp:Material", namespaces=NAMESPACES)
        if material is not None:
            self.material = Material(self.identifier + "-material", material, self.rdf_graph)
        
        leaves_count = support_description.find(".//cmdp:MeasureLeavesCount", namespaces=NAMESPACES)
        if leaves_count is not None:
            self.leaves_count = LeavesCount(self.identifier + "-leaves_count", leaves_count, self.rdf_graph)
        
        height = support_description.find(".//cmdp:height", namespaces=NAMESPACES)
        width= support_description.find(".//cmdp:width", namespaces=NAMESPACES)
        if height is not None:
            self.page_dimensions.append(PageDimension(self.identifier + "-height", height, self.rdf_graph))
        if width is not None:
            self.page_dimensions.append(PageDimension(self.identifier + "-width", width, self.rdf_graph))

    def generate_rdf(self, g: Graph) -> URIRef:
        support_description_node = URIRef(self.identifier)
        g.add((support_description_node, RDF.type, URIRef(base=NAMESPACES["crm"], value="E16_Measurement")))

        has_note = URIRef(base=NAMESPACES["crm"], value="P3_has_note")
        if self.condition:
            g.add((support_description_node, has_note, Literal(self.condition, datatype=XSD.string)))
        
        if self.foliation:
            g.add((support_description_node, RDFS.comment, Literal(self.foliation, datatype=XSD.string)))
        
        if self.material:
            material_node = self.material.generate_rdf(g)
            g.add((support_description_node, URIRef(base=NAMESPACES["crm"], value="P39_measured"), material_node))
        
        if self.leaves_count:
            leaves_count_node = self.leaves_count.generate_rdf(g)
            g.add((support_description_node, URIRef(base=NAMESPACES["crm"], value="P141_assigned"), leaves_count_node))

        for page_dimension in self.page_dimensions:
            page_dimension_node = page_dimension.generate_rdf(g)
            g.add((support_description_node, URIRef(base=NAMESPACES["crm"], value="P40_observed_dimension"), page_dimension_node))

        return support_description_node