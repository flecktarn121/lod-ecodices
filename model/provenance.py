import xml.etree.ElementTree as ET
from model import actor
from model.actor import Actor
from model.author import Author
from model.element import ManuscriptElement
from model.entities import Entities
from model.origin import Origin
from namespaces import NAMESPACES
from rdflib import Graph, URIRef, Literal
from rdflib.namespace import RDF, RDFS, XSD

class Provenance(ManuscriptElement):
    
    def __init__(self, id: str, root: ET.Element=None, graph: Graph=None) -> None:
        super().__init__(id, graph)
        self.provenance = ""
        self.provenance_uris: list[str] = []
        self.note = ""
        self.provenance_type = ""
        self.person: Actor = None

        self.process_provenance(root)
    
    def process_provenance(self, provenance_element: ET.Element) -> None:
        self.provenance = provenance_element.findtext(".//cmdp:provenance", namespaces=NAMESPACES) or ""

        for prov in provenance_element.findall(".//cmdp:provenanceUri", namespaces=NAMESPACES):
            self.provenance_uris.append(prov.text)
        
        self.note = provenance_element.findtext(".//cmdp:note", namespaces=NAMESPACES) or ""
        self.provenance_type = provenance_element.findtext(".//cmdp:personType", namespaces=NAMESPACES) or ""

        actor = provenance_element.find(".//cmdp:PersName", namespaces=NAMESPACES)
        if actor is not None:
            actor = Entities().get_provenance(actor)
            if actor is not None:
                self.person = actor
            else:
                self.person = Actor(f"{self.identifier}-Person", actor, self.rdf_graph)
    
    def generate_rdf(self, g: Graph) -> URIRef:
        provenance_node = URIRef(f"{self.identifier}")
        node_type = URIRef(base=NAMESPACES["crm"], value="E10_Transfer_of_Custody")
        g.add((provenance_node, RDF.type, node_type))

        label = Literal(self.provenance, datatype=XSD.string)
        g.add((provenance_node, RDFS.label, label))

        for uri in self.provenance_uris:
            entities = Entities()
            normalized_uri = entities.normalize_uri(uri)
            
            actor = None
            if normalized_uri in entities.provenance:
                actor = entities.provenance[normalized_uri]
            elif normalized_uri in entities.locations:
                actor = entities.locations[normalized_uri]
            if actor:
                actor_uri = URIRef(actor.identifier)
                g.add((provenance_node, URIRef(base=NAMESPACES["crm"], value="P7_took_place_at"), actor_uri))
                if not actor.is_lod:
                    actor.generate_rdf(g)
            else:
                uri_ref = URIRef(uri)
                g.add((provenance_node, RDFS.seeAlso, uri_ref))
        
        if self.note:
            note_prop = URIRef(base=NAMESPACES["crm"], value="P3_has_note")
            note_literal = Literal(self.note, datatype=XSD.string)
            g.add((provenance_node, note_prop, note_literal))
        
        if self.provenance_type:
            type_prop = URIRef(base=NAMESPACES["crm"], value="P2_has_type")
            type_literal = Literal(self.provenance_type, datatype=XSD.string)
            g.add((provenance_node, type_prop, type_literal))
        
        if self.person:
            person_uri = URIRef(self.person.identifier)
            g.add((provenance_node, URIRef(base=NAMESPACES["crm"], value="P29_custody_received_by"), person_uri))
            if not self.person.is_lod:
                self.person.generate_rdf(g)
        
        return provenance_node