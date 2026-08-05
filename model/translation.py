from rdflib import RDF, XSD, Graph, URIRef, Literal
import xml.etree.ElementTree as ET
from model.person import Person
from model.entities import Entities
from namespaces import NAMESPACES
from .element import ManuscriptElement

class Translation(ManuscriptElement):
    def __init__(self, id: str, root: ET.Element=None, graph: Graph=None) -> None:
        super(Translation, self).__init__(f'{id}', graph)
        self.translator: Person = None
        self.translator_name = ""
        self.translator_status = ""
        self.translator_qualification= ""
        self.translator_context= ""

        self.processTranslation(root)
    
    def processTranslation(self, translation: ET.ElementTree) -> None:
        self.translator_name = translation.findtext("cmdp:translator", namespaces=NAMESPACES)
        self.translator_status = translation.findtext("cmdp:translatorStatus", namespaces=NAMESPACES)
        self.translator_qualification = translation.findtext("cmdp:authorQualification", namespaces=NAMESPACES)
        self.translator_context = translation.findtext("cmdp:scribalContext", namespaces=NAMESPACES)
        
        if self.translator_status and 'anonymous' in self.translator_status.lower():
            return

        translator = Entities().get_person(translation)
        if translator:
            self.translator = translator
        else:
            self.translator = Person(f'{self.identifier}-Author', translation, self.rdf_graph)

    def generate_rdf(self, g: Graph) -> Graph:
        translation_node = URIRef(f"{self.identifier}")
        node_type = URIRef(base=NAMESPACES["crm"], value="E12_Production")
        g.add((translation_node, RDF.type, node_type))

        if self.translator_name:
            g.add((translation_node, URIRef(base=NAMESPACES["crm"], value="P1_is_identified_by"), Literal(self.translator_name, datatype=XSD.string)))

        if self.translator_status:
            g.add((translation_node, URIRef(base=NAMESPACES["bf"], value="status"), Literal(self.translator_status, datatype=XSD.string)))
        
        if self.translator_qualification:
            g.add((translation_node, URIRef(base=NAMESPACES["crm"], value="P2_has_type"), Literal(self.translator_qualification, datatype=XSD.string)))

        if self.translator_context:
            g.add((translation_node, URIRef(base=NAMESPACES["bf"], value="role"), Literal(self.translator_context, datatype=XSD.string)))
        
        if self.translator:
            translator_node = URIRef(self.translator.identifier)
            g.add((translation_node, URIRef(base=NAMESPACES["crm"], value="P14_carried_out_by"), translator_node))
            if not self.translator.is_lod:
                self.translator.generate_rdf(g)

        return translation_node
