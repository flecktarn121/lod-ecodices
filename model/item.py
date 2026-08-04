import xml.etree.ElementTree as ET

from model.authorship import Author
from model.colophon import Colophon
from model.translation import Translation
from model.authorship import Writing
from .locus import Locus
from namespaces import NAMESPACES
from rdflib import Graph, URIRef, Literal
from rdflib.namespace import RDF, RDFS, XSD, DC
from .manuscript_location import ManuscriptLocation
from .element import ManuscriptElement

class Item(ManuscriptElement):
    def __init__(self, id: str, root: ET.Element=None, graph: Graph=None) -> None:
        super(Item, self).__init__(id, graph)
        self.item_order = ""
        self.title = ""
        self.alternative_titles = []
        self.title_uris = []
        self.genre : list[str] = []
        self.note = ""
        self.locus: list[Locus] = []
        self.writing: list[Writing] = []
        self.translations: list[Translation] = []
        self.colophon: Colophon = None

        self.processItem(root)
    
    def processItem(self, item: ET.ElementTree) -> None:
        # Safely read simple text fields
        item_order_el = item.find("cmdp:itemOrder", NAMESPACES)
        self.item_order = (item_order_el.text or "").strip() if item_order_el is not None else ""

        title_el = item.find(".//cmdp:Title/cmdp:title", NAMESPACES)
        self.title = (title_el.text or "").strip() if title_el is not None else ""

        for title_uri in item.findall(".//cmdp:title_uri", NAMESPACES):
            if title_uri is not None and title_uri.text:
                self.title_uris.append(title_uri.text.strip())

        self.process_classes(item)

        self.process_locus(item)

        note = item.find("cmdp:note", NAMESPACES)
        self.note = (note.text or "").strip() if note is not None else ""

        for alt_title in item.findall(".//cmdp:Title/cmdp:altTitle", NAMESPACES):
            if alt_title is not None and alt_title.text:
                self.alternative_titles.append(alt_title.text.strip())
        
        counter = 1
        for author in item.findall(".//cmdp:Author", NAMESPACES):
            if author.find(".//cmdp:author", NAMESPACES) is None: #there exists the Author tag, but it is empty
                continue
            writing_id = f"{self.identifier}-Item{self.item_order}-Authorship{counter}"
            self.writing.append(Writing(writing_id, author, self.rdf_graph))
            counter += 1
        1
        for translator in item.findall(".//cmdp:Translator", NAMESPACES):
            if translator.find(".//cmdp:translator", NAMESPACES) is None: #there exists the Translator tag, but it is empty
                continue
            translation_id = f"{self.identifier}-Item{self.item_order}-Translation{counter}"
            self.translations.append(Translation(translation_id, translator, self.rdf_graph))
            counter += 1
        
        colophon = item.find(".//cmdp:Colophon", NAMESPACES)
        if colophon is not None:
            self.colophon = Colophon(f"{self.identifier}-Item{self.item_order}-Colophon", colophon, self.rdf_graph)

    def process_locus(self, item):
        locus_from = item.find('.//cmdp:locusFrom', namespaces=NAMESPACES)
        if locus_from is not None:
            self.locus.append(Locus(f"{self.identifier}-Item{self.item_order}", locus_from, self.rdf_graph))
        locus_to = item.find('.//cmdp:locusTo', NAMESPACES)
        if locus_to is not None:
            self.locus.append(Locus(f"{self.identifier}-Item{self.item_order}", locus_to, self.rdf_graph))

    def process_classes(self, item):
        for genre_el in item.findall(".//cmdp:Class/cmdp:class", NAMESPACES):
            if genre_el is None:
                continue
            cmd_ns = NAMESPACES.get("cmd", "http://www.clarin.eu/cmd/1")
            attr_key = f'{{{cmd_ns}}}valueConceptLink'
            val = genre_el.attrib.get(attr_key)
            if not val:
                # fallback: look for any attribute that ends with the local name
                for k, v in genre_el.attrib.items():
                    if k.endswith('}valueConceptLink') or k == 'valueConceptLink':
                        val = v
                        break
            if val:
                self.genre.append(val)
    
    def generate_rdf(self, g: Graph) -> URIRef:
        item_node = URIRef(f"{self.identifier}-Item{self.item_order}")
        node_type = URIRef(NAMESPACES.get("lrm", "") + "F5_Item")
        g.add((item_node, RDF.type, node_type))

        g.add((item_node, DC.title, Literal(self.title, datatype=XSD.string)))
        for alt_title in self.alternative_titles:
            alternative = URIRef(base=NAMESPACES["dc"], value="alternative")
            g.add((item_node, alternative, Literal(alt_title, datatype=XSD.string)))
        
        for title_uri in self.title_uris:
            g.add((item_node, RDFS.seeAlso, URIRef(title_uri)))
        
        if len(self.genre) > 0:
            for genre_uri in self.genre:
                # genre_uri is expected to be an IRI (from valueConceptLink); add as has_type
                has_type = URIRef(NAMESPACES.get("crm", "") + "P2_has_type")
                try:
                    g.add((item_node, has_type, URIRef(genre_uri)))
                except Exception:
                    # if genre_uri is not a valid IRI, store as literal fallback
                    g.add((item_node, has_type, Literal(genre_uri, datatype=XSD.string)))

        if self.note:
            has_note = URIRef(base=NAMESPACES["crm"], value="P3_has_note")
            g.add((item_node, has_note, Literal(self.note, datatype=XSD.string)))
        
        for locus in self.locus:
            g.add((item_node, URIRef(base=NAMESPACES["crm"], value="P43_has_dimension"), locus.generate_rdf(g)))
        
        for author in self.writing:
            g.add((item_node, URIRef(base=NAMESPACES["lrm"], value="R28i_was_produced_by"), author.generate_rdf(g)))

        for translator in self.translations:
            g.add((item_node, URIRef(base=NAMESPACES["crm"], value="P108i_was_produced_by"), translator.generate_rdf(g)))
        
        if self.colophon:
            g.add((item_node, URIRef(base=NAMESPACES["lrm"], value="R77_accompanies_or_complements"), self.colophon.generate_rdf(g)))

        return item_node