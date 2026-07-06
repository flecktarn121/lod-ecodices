from rdflib import RDF, RDFS, XSD, Graph, URIRef, Literal
import xml.etree.ElementTree as ET
from model.binding_description import BindingDescription
from model.part import Part
from model.skosmos import VOCABULARIES, Skosmos
from namespaces import NAMESPACES
from .element import ManuscriptElement

class PhysicalDescription(ManuscriptElement):
    def __init__(self, id: str, root: ET.Element=None, graph: Graph=None) -> None:
        super(PhysicalDescription, self).__init__(f'{id}', graph)

        self.form = ""
        self.additions = ""
        self.acc_material = ""
        self.collation = ""
        self.parts: list[Part] = []
        self.binding: BindingDescription = None

        self.processPhysicalDescription(root)
    
    def processPhysicalDescription(self, physical_description: ET.ElementTree) -> None:
        self.form = physical_description.findtext(".//cmdp:form", namespaces=NAMESPACES) or ""
        self.additions = physical_description.findtext(".//cmdp:additions", namespaces=NAMESPACES) or ""
        self.acc_material = physical_description.findtext(".//cmdp:accMat", namespaces=NAMESPACES) or ""
        self.collation = physical_description.findtext(".//cmdp:collation", namespaces=NAMESPACES) or ""

        counter = 1
        for part in physical_description.findall(".//cmdp:Part", namespaces=NAMESPACES):
            part_id = f"{self.identifier}-part{counter}"
            self.parts.append(Part(part_id, part, self.rdf_graph))
            counter += 1

        binding_element = physical_description.find(".//cmdp:BindingDesc", namespaces=NAMESPACES)
        if binding_element is not None:
            self.binding = BindingDescription(f"{self.identifier}-binding", binding_element, self.rdf_graph)

    def generate_rdf(self, g: Graph) -> Graph:
        phys_desc_node = URIRef(f"{self.identifier}")
        node_type = URIRef(base=NAMESPACES["tex"], value="TX1_Written_Text")
        g.add((phys_desc_node, RDF.type, node_type))

        if self.form:
            form = Skosmos().get_concept('objectdescription' ,self.form.lower())
            if form:
                form_node = URIRef(form)
            else:
                form_node = Literal(self.form, datatype=XSD.string)
            consists_of = URIRef(base=NAMESPACES["crm"], value="P45_consists_of")
            g.add((phys_desc_node, consists_of, form_node))
        
        if self.additions:
            has_note = URIRef(base=NAMESPACES["crm"], value="P3_has_note")
            g.add((phys_desc_node, has_note, Literal(self.additions, datatype=XSD.string)))
        
        if self.acc_material:
            g.add((phys_desc_node, RDFS.comment, Literal(self.acc_material, datatype=XSD.string)))
        
        if self.collation:
            has_symbolic_content = URIRef(base=NAMESPACES["crm"], value="P190_has_symbolic_content")
            g.add((phys_desc_node, has_symbolic_content, Literal(self.collation, datatype=XSD.string)))
        
        for part in self.parts:
            part_node = part.generate_rdf(g)
            consists_of = URIRef(base=NAMESPACES["tex"], value="TXP4_has_segment")
            g.add((phys_desc_node, consists_of, part_node))
        
        if self.binding:
            binding_node = self.binding.generate_rdf(g)
            has_binding = URIRef(base=NAMESPACES["crm"], value="P198i_is_held_or_supported_by")
            g.add((phys_desc_node, has_binding, binding_node))

        return phys_desc_node