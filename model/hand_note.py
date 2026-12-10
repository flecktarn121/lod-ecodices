from rdflib import RDF, RDFS, XSD, Graph, URIRef, Literal
import xml.etree.ElementTree as ET
from model.hand_note_creation import HandNoteCreation
from model.locus import Locus
from model.skosmos import Skosmos
from namespaces import NAMESPACES
from .element import ManuscriptElement

class HandNote(ManuscriptElement):
    def __init__(self, id: str, element: ET.Element, graph: Graph, persons: list[ET.Element] = None) -> None:
        super(HandNote, self).__init__(id, graph)
        self.script = ""
        self.hand_note = ""
        self.locus: list[Locus] = [] 
        self.locus_text = ""
        # People of the HandDesc (scribes, owners...), with their role and status
        self.creations: list[HandNoteCreation] = []
        self.process_hand_note(element)
        for index, person in enumerate(persons or [], start=1):
            self.creations.append(HandNoteCreation(f"{self.identifier}-creation_{index}", person, self.rdf_graph))
    
    def process_hand_note(self, hand_note: ET.Element = None) -> None:
        self.script = hand_note.findtext(".//cmdp:script", namespaces=NAMESPACES) or ""
        self.hand_note = hand_note.findtext(".//cmdp:handNote", namespaces=NAMESPACES) or ""
        self.locus_text = hand_note.findtext(".//cmdp:locus", namespaces=NAMESPACES) or ""
        locus_from = hand_note.find(".//cmdp:from", namespaces=NAMESPACES)
        if locus_from is not None:
            self.locus.append(Locus(self.identifier + "-locus_from", locus_from, self.rdf_graph))
        locus_to = hand_note.find(".//cmdp:to", namespaces=NAMESPACES)
        if locus_to is not None:
            self.locus.append(Locus(self.identifier + "-locus_to", locus_to, self.rdf_graph))
    
    def generate_rdf(self, g: Graph) -> URIRef:
        hand_note_node = URIRef(self.identifier)
        g.add((hand_note_node, RDF.type, URIRef(base=NAMESPACES["crm"], value="TX10_Style")))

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

        if self.locus_text:
            locus_literal = Literal(self.locus_text, datatype=XSD.string)
            g.add((hand_note_node, RDFS.comment, locus_literal))

        for locus in self.locus:
            g.add((hand_note_node, URIRef(base=NAMESPACES["crm"], value="P43_has_dimension"), locus.generate_rdf(g)))

        for creation in self.creations:
            g.add((hand_note_node, URIRef(base=NAMESPACES["crm"], value="P94i_was_created_by"), creation.generate_rdf(g)))

        return hand_note_node