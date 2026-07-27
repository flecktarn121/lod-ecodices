from asyncio import graph
from venv import logger
import xml.etree.ElementTree as ET
import os
import logging
import config

from rdflib import Graph
from io import StringIO
from model.manuscript import Manuscript 
from model.entities import Entities
from namespaces import NAMESPACES
from pyrudof import Rudof, RudofConfig, ShExFormat, RDFFormat, ResultShexValidationFormat
from rdflib.contrib.graphdb.client import GraphDBClient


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
    g.serialize(destination=f"{config.RDF_DIRECTORY}/locations.ttl", format="turtle")

    g = Graph()
    bind_namespaces(g)
    for person in set(entities.people.values()):
        person.generate_rdf(g)
    g.serialize(destination=f"{config.RDF_DIRECTORY}/people.ttl", format="turtle")

    g = Graph()
    bind_namespaces(g)
    for actor in set(entities.provenance.values()):
        actor.generate_rdf(g)
    g.serialize(destination=f"{config.RDF_DIRECTORY}/provenance.ttl", format="turtle")

def bind_namespaces(graph: Graph) -> None:
    for prefix, namespace in NAMESPACES.items():
        graph.bind(prefix, namespace)

def validate_rdf() -> str:
    rudof = Rudof(RudofConfig())
    rudof.read_shex('ecodices.shex', format=ShExFormat.ShExC)

    for filename in os.listdir(config.RDF_DIRECTORY):
        if filename.endswith(".ttl"):
            filepath = os.path.join(config.RDF_DIRECTORY, filename)
            rudof.read_data(filepath, format=RDFFormat.Turtle, merge=True)
    rudof.read_shapemap('ecodices.sm')
        
    rudof.validate_shex()
    return rudof.serialize_shex_validation_results(format=ResultShexValidationFormat.Csv)
    
def load_into_triple_store() -> None:
    g = Graph()
    for filename in os.listdir(config.RDF_DIRECTORY):
        if filename.endswith(".ttl"):
            filepath = os.path.join(config.RDF_DIRECTORY, filename)
            g.parse(filepath, format="turtle")

    for filename in os.listdir(config.ONTOLOGY_DIRECTORY):
        if filename.endswith(".xml"):
            filepath = os.path.join(config.ONTOLOGY_DIRECTORY, filename)
            g.parse(filepath, format="xml")

    for filename in os.listdir(config.SKOSMOS_DIRECTORY):
        if filename.endswith(".ttl"):
            filepath = os.path.join(config.SKOSMOS_DIRECTORY, filename)
            g.parse(filepath, format="turtle")

    with GraphDBClient(config.graphdb_server) as client:
        user = client.login(config.graphdb_user, config.graphdb_password)
        token = user.token

    with GraphDBClient(config.graphdb_server, auth=token) as token_client:
        repository = token_client.repositories.get(config.graphdb_repository)
        with repository.transaction() as tx:
            try:
                #Trick to delete all data with transactions
                previous_data = tx.get()
                tx.delete(previous_data)
                for prefix, namespace in NAMESPACES.items():
                    tx.repo.namespaces.set(prefix, namespace)
                tx.upload(g)
            except Exception:
                logger.exception("Failed to update repository, rolling back transaction")
                tx.rollback()
                raise
            else:
                tx.commit()
                logger.info("Repository updated successfully")

def main():
    logging.basicConfig(level=logging.INFO)
    directory = "ecodices-files"
    files = load_files(directory)
    for filename, file in files.items():
        try:
            doc = Manuscript(NAMESPACES["ecodices"] + filename.removeprefix("record-"), file)
            graph = Graph()
            bind_namespaces(graph)
            doc.generate_rdf(graph)
            graph.serialize(destination=f"{config.RDF_DIRECTORY}/{filename}.ttl", format="turtle")
        except Exception as e:
            logging.exception("Error processing %s", filename)
    
    serialize_entities()

    logging.info(f"Loaded {len(files)} XML files from {directory}")
    results = validate_rdf()
    failed_results = [line for line in results.splitlines() if 'FAIL' in line]
    if len(failed_results) > 0:
        logging.error("RDF validation failed. Please check the output.csv file for details.")
        with open("output.csv", "w") as f:
            f.write("node,shape,status,details\n")
            for failed_result in failed_results:
                f.write(failed_result + "\n")
    else:
        logging.info("RDF validation passed.")
        logging.info("Loading knowledge graph into triple store...")
        load_into_triple_store()

if __name__ == "__main__": main()