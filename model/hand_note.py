from rdflib import RDF, RDFS, XSD, Graph, URIRef, Literal
import xml.etree.ElementTree as ET
from model.author import Author
from model.locus import Locus
from model.skosmos import VOCABULARIES, Skosmos
from namespaces import NAMESPACES
from .element import ManuscriptElement

class HandNote(ManuscriptElement):
    def __init__(self, id: str, element: ET.Element, graph: Graph) -> None:
        super().__init__(id, graph)
        self.script = ""
        self.hand_note = ""
        self.locus: list[Locus] = [] #TODO look how to process it
        self.authors: list[Author] = []
        self.process_hand_note(element)
    
    def process_hand_note(self, hand_note: ET.Element = None) -> None:
        self.script = hand_note.findtext(".//cmdp:script", namespaces=NAMESPACES) or ""
        self.note = hand_note.findtext(".//cmdp:handNote", namespaces=NAMESPACES) or ""
    
    def generate_rdf(self, g: Graph) -> URIRef:
        hand_note_node = URIRef(self.identifier)
        g.add((hand_note_node, RDF.type, URIRef(base=NAMESPACES["crm"], value="E34_Inscription")))

        if self.script:
            has_type = URIRef(base=NAMESPACES["crm"], value="P2_has_type")
            script = Skosmos().get_concept('hand',self.script.lower())
            if script:
                script_node = URIRef(script)
            else:
                script_node = Literal(self.script, datatype=XSD.string)
            g.add((hand_note_node, has_type, script_node))

        if self.hand_note:
            note_literal = Literal(self.hand_note, datatype=XSD.string)
            has_note = URIRef(base=NAMESPACES["crm"], value="P3_has_note")
            g.add((hand_note_node, has_note, note_literal))
        
        

        return hand_note_node