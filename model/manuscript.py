import xml.etree.ElementTree as ET
from model.bibliography import Bibliography
from model.element import ManuscriptElement
from model.licence import Licence
from model.origin import Origin
from model.physical_description import PhysicalDescription
from model.provenance import Provenance
from model.acquisition import Acquisition
from namespaces import NAMESPACES
from rdflib import Graph, URIRef, Literal
from rdflib.namespace import RDF, RDFS, XSD
from .manuscript_description import ManuscriptDescription

class Manuscript(ManuscriptElement):

    def __init__(self, id: str, root: ET.Element=None) -> None:
        super(Manuscript, self).__init__(id)
        self.id = id
        self.title = ""
        self.creator = ""
        self.summary = ""
        #self.rdf_graph = KnowledgeGraph().graph
        self.rdf_graph = Graph()
        self.manuscript_description: ManuscriptDescription = None
        self.physical_description: PhysicalDescription = None
        self.origin: Origin = None
        self.provenance: Provenance = None
        self.acquisition: Acquisition = None
        self.licence: Licence = None
        self.bibliography: list[Bibliography] = []

        self.processManuscript(id, root)

    def processManuscript(self, filename: str, file: ET.ElementTree) -> None:
        print(f"Processing manuscript: {filename}") 

        root = file.getroot().find(".//cmdp:eCodices", NAMESPACES)
        self.id = filename
        self.title = root.find("cmdp:Title/cmdp:title", NAMESPACES).text
        self.creator = root.find(".//cmdp:creator", NAMESPACES).text
        self.summary = root.find(".//cmdp:summary", NAMESPACES).text
        msDescription = root.find(".//cmdp:ManuscriptDescription", NAMESPACES)
        msIdentifier = root.find(".//cmdp:MsIdentifier", NAMESPACES)
        physicalDescription = root.find(".//cmdp:PhysDesc", NAMESPACES)
        self.manuscript_description = ManuscriptDescription(f'{self.id}#ManuscriptDescription', msDescription, msIdentifier, self.rdf_graph)

        if physicalDescription is not None:
            self.physical_description = PhysicalDescription(f'{self.id}#PhysDesc', physicalDescription, self.rdf_graph)

        origin = root.find(".//cmdp:Origin", NAMESPACES)
        if origin is not None:
            self.origin = Origin(f'{self.id}#Origin', origin, self.rdf_graph)
        
        provenance = root.find(".//cmdp:Provenance", NAMESPACES)
        if provenance is not None:
            self.provenance = Provenance(f'{self.id}#Provenance', provenance, self.rdf_graph)

        acquisition = root.find(".//cmdp:Acquisition", NAMESPACES)
        if acquisition is not None:
            self.acquisition = Acquisition(f'{self.id}#Acquisition', acquisition, self.rdf_graph)

        licence = root.find(".//cmdp:Availability", NAMESPACES)
        if licence is not None:
            self.licence = Licence(f'{self.id}#Licence', licence, self.rdf_graph)

        for entry in root.findall(".//cmdp:Bibliography", NAMESPACES):
            self.bibliography.append(Bibliography(f'{self.id}#Bibliography{len(self.bibliography)+1}', entry, self.rdf_graph))

    def generate_rdf(self, g: Graph) -> Graph:
        document = URIRef(self.id)
        node_type = URIRef(base=NAMESPACES["crm"], value="E31_Document")
        g.add((document, RDF.type, node_type))
        label = Literal(self.title, datatype=XSD.string)
        g.add((document, RDFS.label, label))

        is_identified_by = URIRef(base=NAMESPACES["crm"], value="P1_is_identified_by")
        g.add((document, is_identified_by, label))

        right_held_by = URIRef(base=NAMESPACES["crm"], value="P105_right_held_by")
        g.add((document, right_held_by, Literal(self.creator, datatype=XSD.string)))

        has_note = URIRef(base=NAMESPACES["crm"], value="P3_has_note")
        g.add((document, has_note, Literal(self.summary, datatype=XSD.string)))

        refers_to = URIRef(base=NAMESPACES["crm"], value="P67_refers_to")
        g.add((document, refers_to, self.manuscript_description.generate_rdf(g)))

        if self.physical_description:
            is_carried_by = URIRef(base=NAMESPACES["crm"], value="P128i_is_carried_by")
            g.add((document, is_carried_by, self.physical_description.generate_rdf(g)))
        
        if self.origin:
            was_produced_by = URIRef(base=NAMESPACES["crm"], value="P92i_was_brought_into_existence_by")
            g.add((document, was_produced_by, self.origin.generate_rdf(g)))

        if self.provenance:
            motivated = URIRef(base=NAMESPACES["crm"], value="P17i_motivated")
            g.add((document, motivated, self.provenance.generate_rdf(g)))
        
        if self.acquisition:
            was_initiated_by = URIRef(base=NAMESPACES["crm"], value="P16i_was_used_for")
            g.add((document, was_initiated_by, self.acquisition.generate_rdf(g)))

        if self.licence:
            classified_by = URIRef(base=NAMESPACES["crm"], value="P41i_was_classified_by")
            g.add((document, classified_by, self.licence.generate_rdf(g)))
        
        for bibliography in self.bibliography:
            is_referred_to_by = URIRef(base=NAMESPACES["crm"], value="P67i_is_referred_to_by")
            g.add((document, is_referred_to_by, bibliography.generate_rdf(g)))

        return g