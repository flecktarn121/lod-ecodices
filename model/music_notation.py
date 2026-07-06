from rdflib import RDF, RDFS, XSD, Graph, URIRef, Literal
import xml.etree.ElementTree as ET
from model.hand_note import HandNote
from model.skosmos import VOCABULARIES, Skosmos
from namespaces import NAMESPACES
from .element import ManuscriptElement

class MusicNotation(ManuscriptElement):

    def __init__(self, id: str, element: ET.Element, graph: Graph) -> None:
        super().__init__(id, graph)
        self.type = ""
        self.note = ""

        self.process_music_notation(element)
    
    def process_music_notation(self, music_notation: ET.Element = None) -> None:
        self.type = music_notation.findtext(".//cmdp:musicNotation", namespaces=NAMESPACES) or ""
        self.note = music_notation.findtext(".//cmdp:note", namespaces=NAMESPACES) or ""
    
    def generate_rdf(self, g: Graph) -> URIRef:
        music_notation_node = URIRef(self.identifier)
        g.add((music_notation_node, RDF.type, URIRef(base=NAMESPACES["crm"], value="E29_Design_or_Procedure")))

        if self.type:
            has_type = URIRef(base=NAMESPACES["crm"], value="P2_has_type")
            type = Skosmos().get_concept('musicnotation',self.type.lower())
            if type:
                music_notation_type_node = URIRef(type)
            else:
                music_notation_type_node = Literal(self.type, datatype=XSD.string)
            g.add((music_notation_node, has_type, music_notation_type_node))

        if self.note:
            note_literal = Literal(self.note, datatype=XSD.string)
            has_note = URIRef(base=NAMESPACES["crm"], value="P3_has_note")
            g.add((music_notation_node, has_note, note_literal))

        return music_notation_node