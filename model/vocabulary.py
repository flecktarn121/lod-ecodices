from rdflib import Graph, Literal
from rdflib.plugins.sparql import prepareQuery

from namespaces import NAMESPACES

class Vocabulary:
    def __init__(self, filepath: str):
        self.graph = Graph()
        self.entries = {}
        self.search_query = prepareQuery("""
        SELECT ?concept ?label
        WHERE {
            ?concept a skos:Concept .
            ?concept skos:prefLabel ?label .
            FILTER(CONTAINS(LCASE(STR(?label)), LCASE(?labelInput)))
        }
        """, initNs={"skos": NAMESPACES["skos"]})

        self.graph.parse(filepath, format="turtle")

    def get_concept(self, label: str) -> str:
        if label is not None and label.lower() in self.entries:
            return self.entries[label.lower()]
        else:
            results = list(self.graph.query(self.search_query, initBindings={"labelInput": Literal(label.lower())}))
            if len(results) > 0:
                concept = str(results[0].concept)
                self.entries[label.lower()] = concept
                return concept
        return None

    
