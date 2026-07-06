import xml.etree.ElementTree as ET

from rdflib import Graph
from model.manuscript import Manuscript 
import os
import csv
import logging

from model.entities import Entities
from model.skosmos import Skosmos
from namespaces import NAMESPACES

def load_files(directory: str) -> dict:
    files = {}

    for filename in os.listdir(directory):
        if filename.endswith(".xml"):
            filepath = os.path.join(directory, filename)
            with open(filepath, "r") as f:
                files[filename.removesuffix(".xml")] = ET.parse(filepath)

    return files

def serialize_entities() -> None:
    entities = Entities()
    g = Graph()

    bind_namespaces(g)
    for location in set(entities.locations.values()):
        location.generate_rdf(g)
    g.serialize(destination="rdf/locations.ttl", format="turtle")

    g = Graph()
    bind_namespaces(g)
    for person in set(entities.people.values()):
        person.generate_rdf(g)
    g.serialize(destination="rdf/people.ttl", format="turtle")

    g = Graph()
    bind_namespaces(g)
    for actor in set(entities.provenance.values()):
        actor.generate_rdf(g)
    g.serialize(destination="rdf/provenance.ttl", format="turtle")

def bind_namespaces(graph: Graph) -> None:
    for prefix, namespace in NAMESPACES.items():
        graph.bind(prefix, namespace)


def main():
    logging.basicConfig(level=logging.INFO)
    directory = "ecodices-files"
    skosmos = Skosmos()
    files = load_files(directory)
    for filename, file in files.items():
        try:
            doc = Manuscript(NAMESPACES["ecodices"] + filename.removeprefix("record-"), file)
            graph = Graph()
            bind_namespaces(graph)
            doc.generate_rdf(graph)
            graph.serialize(destination=f"rdf/{filename}.ttl", format="turtle")
        except Exception as e:
            logging.exception("Error processing %s", filename)
    
    serialize_entities()

    logging.info(f"Loaded {len(files)} XML files from {directory}")

if __name__ == "__main__": main()