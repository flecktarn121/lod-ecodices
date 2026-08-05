import xml.etree.ElementTree as ET
from model.element import ManuscriptElement
from model.skosmos import Skosmos
from namespaces import NAMESPACES
from rdflib import Graph, URIRef, Literal
from rdflib.namespace import RDF, XSD
from .manuscript_location import ManuscriptLocation
from .item import Item

class ManuscriptDescription(ManuscriptElement):
    def __init__(self, id: str, ms_desc: ET.Element=None, ms_identifier: ET.Element=None, graph: Graph=None) -> None:
        super(ManuscriptDescription, self).__init__(id, graph)
        self.id = id
        self.language: str | None = None
        self.location: ManuscriptLocation = None
        self.items: list[Item] = []
        self.summary: str | None = None
        self.rdf_graph = graph
        self.processManuscriptDesscription(ms_desc, ms_identifier)

    def processManuscriptDesscription(self, manuscriptDesc: ET.ElementTree, msIdentifier: ET.ElementTree) -> None:
        language = manuscriptDesc.find(".//cmdp:textLang/cmdp:textLang", NAMESPACES)
        #There are certain cases on which the language is not present or the tag exists, but has no text
        if language is None:
            self.language = None
        else:
            text = (language.text or "").strip()
            self.language = text if text else None
        self.location = ManuscriptLocation(self.id, msIdentifier, self.rdf_graph)

        self.summary = manuscriptDesc.findtext(path=".//cmdp:summary", namespaces=NAMESPACES)

        # search recursively for Item elements (may be nested under Contents, etc.)
        for item in manuscriptDesc.findall(".//cmdp:Item", NAMESPACES):
            self.items.append(Item(self.id, item, self.rdf_graph))

    def generate_rdf(self, g: Graph) -> URIRef:
        if self.rdf_graph is None: self.rdf_graph = Graph(base=NAMESPACES["ecodices"])

        manuscript = URIRef(self.id)
        node_type = URIRef(base=NAMESPACES["lrm"], value="F3_Manifestation")
        g.add((manuscript, RDF.type, node_type))

        has_language = URIRef(base=NAMESPACES["crm"], value="P72_has_language")
        if self.language is not None:
            skosmos_entry = Skosmos().get_concept('language',self.language.lower())
            if skosmos_entry:
                language_node = URIRef(skosmos_entry)
            else: 
                language_node = Literal(self.language, datatype=XSD.string)
            g.add((manuscript, has_language, language_node))

        has_current_permanent_location = URIRef(base=NAMESPACES["crm"], value="P54_has_current_permanent_location")
        g.add((manuscript, has_current_permanent_location, self.location.generate_rdf(g)))

        if self.summary is not None:
            has_note = URIRef(base=NAMESPACES["crm"], value="P3_has_note")
            g.add((manuscript, has_note, Literal(self.summary, datatype=XSD.string)))

        for item in self.items:
            g.add((manuscript, URIRef(base=NAMESPACES["lrm"], value="R71_has_part"), item.generate_rdf(g)))

        return manuscript
