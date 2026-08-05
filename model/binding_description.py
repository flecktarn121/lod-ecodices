from rdflib import RDF, XSD, Graph, URIRef, Literal
import xml.etree.ElementTree as ET
from model.binding import Binding
from namespaces import NAMESPACES
from .element import ManuscriptElement

class BindingDescription(ManuscriptElement):
    def __init__(self, id: str, element: ET.Element, graph: Graph) -> None:
        super(BindingDescription, self).__init__(id, graph)
        self.description = ""
        self.binding: list[Binding] = []

        self.process_binding_description(element)
    
    def process_binding_description(self, binding_description: ET.Element) -> None:
        self.description = binding_description.findtext(".//cmdp:bindingDescription", namespaces=NAMESPACES) or ""
        for binding in binding_description.findall(".//cmdp:Person", namespaces=NAMESPACES):
            binding_id = f"{self.identifier}-binding{len(self.binding)+1}"
            self.binding.append(Binding(binding_id, binding, self.rdf_graph))
    
    def generate_rdf(self, g: Graph) -> Graph:
        binding_node = URIRef(f"{self.identifier}")
        node_type = URIRef(base=NAMESPACES["crm"], value="E22_Human-Made_Object")
        g.add((binding_node, RDF.type, node_type))

        if self.description:
            has_note = URIRef(base=NAMESPACES["crm"], value="P3_has_note")
            g.add((binding_node, has_note, Literal(self.description, datatype=XSD.string)))
        
        for binding in self.binding:
            node = binding.generate_rdf(g)
            created_by = URIRef(base=NAMESPACES["crm"], value="P94i_was_created_by")
            g.add((binding_node, created_by, node))
        
        return binding_node