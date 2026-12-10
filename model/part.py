from rdflib import RDF, XSD, Graph, URIRef, Literal
import xml.etree.ElementTree as ET
from model.decoration import Decoration
from model.hand_note import HandNote
from model.layout import Layout
from model.music_notation import MusicNotation
from model.support_description import SupportDescription
from namespaces import NAMESPACES
from .element import ManuscriptElement

class Part(ManuscriptElement):

    def __init__(self, id: str, element: ET.Element, graph: Graph) -> None:
        super(Part, self).__init__(id, graph)
        self.shelfmark_plus_range = ""
        self.support_description: SupportDescription = None
        self.hand_note: list[HandNote] = []
        self.music_notation: MusicNotation = None
        self.decoration: Decoration = None
        self.layout: Layout = None

        self.process_part(element)
    
    def process_part(self, part: ET.Element = None) -> None:
        self.shelfmark_plus_range = part.findtext(".//cmdp:shelfmarkPlusPageRange", namespaces=NAMESPACES) or ""

        support_description = part.find(".//cmdp:SupportDesc", namespaces=NAMESPACES)
        if support_description is not None:
            self.support_description = SupportDescription(self.identifier + "-support_description", support_description, self.rdf_graph)

        for hand_desc in part.findall("cmdp:HandDesc", namespaces=NAMESPACES):
            # The people (scribes, owners...) are siblings of the HandNotes in the HandDesc:
            # they are attached to the first HandNote
            persons = hand_desc.findall("cmdp:Person", namespaces=NAMESPACES)
            for index, hand in enumerate(hand_desc.findall("cmdp:HandNote", namespaces=NAMESPACES)):
                self.hand_note.append(HandNote(self.identifier + f"-hand_note_{len(self.hand_note)+1}", hand, self.rdf_graph,
                                               persons if index == 0 else None))

        music_notation = part.find(".//cmdp:MusicNotation", namespaces=NAMESPACES)
        if music_notation is not None:
            self.music_notation = MusicNotation(self.identifier + "-music_notation", music_notation, self.rdf_graph)
        
        decoration = part.find(".//cmdp:DecoDesc", namespaces=NAMESPACES)
        if decoration is not None:
            self.decoration = Decoration(self.identifier + "-decoration", decoration, self.rdf_graph)
        
        layout = part.find(".//cmdp:Layout", namespaces=NAMESPACES)
        if layout is not None:
            self.layout = Layout(self.identifier + "-layout", layout, self.rdf_graph)
    
    def generate_rdf(self, g: Graph) -> URIRef:
        part_node = URIRef(self.identifier)
        g.add((part_node, RDF.type, URIRef(base=NAMESPACES["tex"], value="TX7_Written_Text_Segment"))) 

        if self.shelfmark_plus_range:
            is_identified_by = URIRef(base=NAMESPACES["crm"], value="P1_is_identified_by")
            g.add((part_node, is_identified_by, Literal(self.shelfmark_plus_range, datatype=XSD.string)))
    
        if self.support_description:
            support_description_node = self.support_description.generate_rdf(g)
            was_measured_by = URIRef(base=NAMESPACES["crm"], value="P39i_was_measured_by")
            g.add((part_node, was_measured_by, support_description_node))
        
        for hand_note in self.hand_note:
            has_style = URIRef(base=NAMESPACES["tex"], value="TXP12_has_style")
            g.add((part_node, has_style, hand_note.generate_rdf(g)))
        
        if self.music_notation:
            shows_visual_item = URIRef(base=NAMESPACES["crm"], value="P130_shows_features_of")
            g.add((part_node, shows_visual_item, self.music_notation.generate_rdf(g)))

        if self.decoration:
            shows_visual_item = URIRef(base=NAMESPACES["crm"], value="P65_shows_visual_item")
            g.add((part_node, shows_visual_item, self.decoration.generate_rdf(g)))

        if self.layout:
            shows_visual_item = URIRef(base=NAMESPACES["crm"], value="P62_depicts")
            g.add((part_node, shows_visual_item, self.layout.generate_rdf(g)))

        return part_node