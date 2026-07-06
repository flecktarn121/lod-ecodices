from rdflib import RDF, RDFS, XSD, Graph, URIRef, Literal
import xml.etree.ElementTree as ET
from model.skosmos import VOCABULARIES, Skosmos
from namespaces import NAMESPACES
from .element import ManuscriptElement

class Material(ManuscriptElement):
    def __init__(self, id: str, element: ET.Element, graph: Graph) -> None:
        super().__init__(id, graph)
        self.material_type = ""
        self.note = ""
        self.process_material(element)
    
    def process_material(self, material: ET.Element = None) -> None:
        self.material_type = material.findtext(".//cmdp:material", namespaces=NAMESPACES) or ""
        self.note = material.findtext(".//cmdp:note", namespaces=NAMESPACES) or ""
    
    def generate_rdf(self, g: Graph) -> URIRef:
        material_node = URIRef(self.identifier)
        g.add((material_node, RDF.type, URIRef(NAMESPACES["crm"] + "E18_Physical_Thing")))

        if self.material_type:
            material_type = Skosmos().get_concept('material',self.material_type.lower())
            if material_type:
                material_type_node = URIRef(material_type)
            else:
                material_type_node = Literal(self.material_type, datatype=XSD.string)
            has_type = URIRef(base=NAMESPACES["crm"], value="P2_has_type")
            g.add((material_node, has_type, material_type_node))
        
        if self.note:
            note_literal = Literal(self.note, datatype=XSD.string)
            has_note = URIRef(base=NAMESPACES["crm"], value="P3_has_note")
            g.add((material_node, has_note, note_literal))

        return material_node