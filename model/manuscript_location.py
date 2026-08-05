import xml.etree.ElementTree as ET
from model.element import ManuscriptElement
from model.skosmos import Skosmos
from namespaces import NAMESPACES
from rdflib import Graph, URIRef, Literal
from rdflib.namespace import RDF, RDFS, XSD

class ManuscriptLocation(ManuscriptElement):
    def __init__(self, id: str, root: ET.Element=None, graph: Graph=None) -> None:
        super(ManuscriptLocation, self).__init__(id, graph if graph else Graph())
        self.id = id
        self.settlement = ""
        self.repository = ""
        self.shelfmark = ""
        self.former_shelfmark = ""
        self.rdf_graph = graph if graph is not None else Graph(base=NAMESPACES["ecodices"])
        self.processManuscriptLocation(root)

    def processManuscriptLocation(self, location: ET.ElementTree) -> URIRef:
        #Repository
        repository = location.findtext("cmdp:repository", namespaces=NAMESPACES)
        self.repository = repository if repository is not None else ""
        #Settlement
        settlement = location.findtext("cmdp:settlement", namespaces=NAMESPACES)
        self.settlement = settlement if settlement is not None else ""
        #Shelfmark
        self.shelfmark = location.find("cmdp:shelfmark", NAMESPACES).text
        #Former shelfmark
        former_shelfmark =location.find("cmdp:formerShelfmark", NAMESPACES)
        self.former_shelfmark = former_shelfmark.text if former_shelfmark is not None else ""

    def generate_rdf(self, g: Graph) -> URIRef:
        location_node = URIRef(self.id+ "ManuscriptLocation")
        node_type = URIRef(base=NAMESPACES["crm"], value="E53_Place")
        g.add((location_node, RDF.type, node_type))

        place = URIRef(base=NAMESPACES["bf"], value="place")
        settlement = Skosmos().get_concept('settlement',self.settlement.lower())
        if settlement:
            settlement_node = URIRef(settlement)
        else:
            settlement_node = Literal(self.settlement, datatype=XSD.string)
        g.add((location_node, place, settlement_node))

        physical_location = URIRef(base=NAMESPACES["bf"], value="physicalLocation")
        repository = Skosmos().get_concept('repository', self.repository.lower())
        if repository:
            repository_node = URIRef(repository)
        else:
            repository_node = Literal(self.repository, datatype=XSD.string)
        g.add((location_node, physical_location, repository_node))

        label = Literal(self.shelfmark, datatype=XSD.string)
        g.add((location_node, URIRef(base=NAMESPACES["bf"], value="shelfMark"), label))

        if len(self.former_shelfmark) > 0:
            comment = Literal(self.former_shelfmark, datatype=XSD.string)
            g.add((location_node, RDFS.comment, comment))

        return location_node

