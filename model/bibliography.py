import xml.etree.ElementTree as ET
import validators
from namespaces import NAMESPACES
from rdflib import RDF, RDFS, XSD, Graph, Literal, URIRef 
from .element import ManuscriptElement

class Bibliography(ManuscriptElement):
    def __init__(self, id: str, root: ET.Element=None, graph: Graph=None) -> None:
        super(Bibliography, self).__init__(id, graph)
        self.title = ""
        self.online_resource = ""
        self.note = ""
        self.zotero_group_item_link = ""

        self.process_bibliography(root)
    
    def process_bibliography(self, licence: ET.ElementTree) -> None:
        self.title= licence.findtext(".//cmdp:shortTitle", namespaces=NAMESPACES) or ""
        self.online_resource = licence.findtext(".//cmdp:onlineResource", namespaces=NAMESPACES) or ""
        self.note = licence.findtext(".//cmdp:note", namespaces=NAMESPACES) or ""
        self.zotero_group_item_link = licence.findtext(".//cmdp:zoteroGroupItemLink", namespaces=NAMESPACES) or ""

    def generate_rdf(self, g: Graph) -> URIRef:
        bibliography_node = URIRef(f"{self.identifier}")
        node_type = URIRef(base=NAMESPACES["crm"], value="E73_Information_Object")
        g.add((bibliography_node, RDF.type, node_type))

        if self.title:
            has_title = URIRef(base=NAMESPACES["crm"], value="P102_has_title")
            g.add((bibliography_node, has_title, Literal(self.title, datatype=XSD.string)))
        
        if self.online_resource:
            g.add((bibliography_node, RDFS.isDefinedBy, URIRef(self.online_resource.strip())))
        
        if self.note:
            note_prop = URIRef(base=NAMESPACES["crm"], value="P3_has_note")
            note_literal = Literal(self.note, datatype=XSD.string)
            g.add((bibliography_node, note_prop, note_literal))
        
        #Extra check for a strange zotero link in manuscript 1450554395
        if self.zotero_group_item_link and validators.url(self.zotero_group_item_link.strip()):
            zotero_uri = URIRef(self.zotero_group_item_link.strip())
            g.add((bibliography_node, RDFS.seeAlso, zotero_uri))
        
        return bibliography_node
