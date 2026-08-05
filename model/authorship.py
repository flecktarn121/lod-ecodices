from rdflib import RDF, XSD, Graph, URIRef, Literal
import xml.etree.ElementTree as ET
from model.person import Person
from model.entities import Entities
from namespaces import NAMESPACES
from .element import ManuscriptElement

class Authorship(ManuscriptElement):
    def __init__(self, id: str, root: ET.Element=None, graph: Graph=None) -> None:
        super(Authorship, self).__init__(f'{id}', graph)
        self.author: Person = None
        self.author_name = ""
        self.author_status = ""
        self.author_qualification= ""
        self.author_context= ""
        self.note = ""

        self.processWriting(root)
    
    def processWriting(self, writing: ET.ElementTree) -> None:
        self.author_name = writing.findtext("cmdp:author", namespaces=NAMESPACES)
        self.author_status = writing.findtext("cmdp:authorStatus", namespaces=NAMESPACES)
        self.author_qualification = writing.findtext("cmdp:authorQualification", namespaces=NAMESPACES)
        self.author_context = writing.findtext("cmdp:scribalContext", namespaces=NAMESPACES)
        self.note = writing.findtext("cmdp:note", namespaces=NAMESPACES)

        if self.author_status and 'anonymous' in self.author_status.lower():
            return

        author = Entities().get_person(writing)
        if author:
            self.author = author
        else:
            self.author = Person(f'{self.identifier}-Author', writing, self.rdf_graph)

    def generate_rdf(self, g: Graph) -> Graph:
        writing_node = URIRef(f"{self.identifier}")
        node_type = URIRef(base=NAMESPACES["lrm"], value="F32_Item_Production_Event")
        g.add((writing_node, RDF.type, node_type))

        if self.author_name:
            g.add((writing_node, URIRef(base=NAMESPACES["crm"], value="P1_is_identified_by"), Literal(self.author_name, datatype=XSD.string)))

        if self.author_status:
            g.add((writing_node, URIRef(base=NAMESPACES["bf"], value="status"), Literal(self.author_status, datatype=XSD.string)))
        
        if self.author_qualification:
            g.add((writing_node, URIRef(base=NAMESPACES["crm"], value="P2_has_type"), Literal(self.author_qualification, datatype=XSD.string)))

        if self.author_context:
            g.add((writing_node, URIRef(base=NAMESPACES["bf"], value="role"), Literal(self.author_context, datatype=XSD.string)))
        
        if self.note:
            g.add((writing_node, URIRef(base=NAMESPACES["crm"], value="P3_has_note"), Literal(self.note, datatype=XSD.string)))
        
        if self.author:
            author_node = URIRef(self.author.identifier)
            g.add((writing_node, URIRef(base=NAMESPACES["crm"], value="P14_carried_out_by"), author_node))
            if not self.author.is_lod:
                self.author.generate_rdf(g)

        return writing_node
