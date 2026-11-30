import xml.etree.ElementTree as ET
import os
import logging
import config
import logging

from logging.handlers import RotatingFileHandler
from rdflib import Graph
from model.manuscript import ManuscriptObject 
from model.entities import Entities
from namespaces import NAMESPACES
from pyrudof import Rudof, RudofConfig, ShExFormat, RDFFormat, ResultShexValidationFormat
from rdflib.contrib.graphdb.client import GraphDBClient


def setup_logging() -> logging.Logger:
    logger = logging.getLogger("ecodices-rdf")
    logger.setLevel(logging.INFO)

    handler = RotatingFileHandler(
        config.LOG_FILE,
        maxBytes=5 * 1024 * 1024,  # 5 MB
        backupCount=5,             # keep 5 rotated logs
        encoding="utf-8",
    )
    formatter = logging.Formatter(
        "%(asctime)s %(levelname)s %(name)s: %(message)s"
    )
    handler.setFormatter(formatter)
    logger.addHandler(handler)

    return logger

logger = setup_logging()

def load_files(directory: str) -> dict:
    files = {}

    for filename in os.listdir(directory):
        if filename.endswith(".xml"):
            filepath = os.path.join(directory, filename)
            with open(filepath, "r") as f:
                files[filename.removesuffix(".xml")] = ET.parse(filepath)

    return files

def load_entities(g: Graph) -> None:
    entities = Entities()

    for location in set(entities.locations.values()):
        location.generate_rdf(g)

    for person in set(entities.people.values()):
        person.generate_rdf(g)

    for actor in set(entities.provenance.values()):
        actor.generate_rdf(g)

def bind_namespaces(graph: Graph) -> None:
    for prefix, namespace in NAMESPACES.items():
        graph.bind(prefix, namespace)

def validate_rdf(g: Graph) -> str:
    rudof = Rudof(RudofConfig())

    rudof.read_shex('ecodices.shex', format=ShExFormat.ShExC)
    rudof.read_data(g.serialize(format="turtle"), format=RDFFormat.Turtle, merge=True)
    rudof.read_shapemap('ecodices.sm')
    rudof.validate_shex()

    return rudof.serialize_shex_validation_results(format=ResultShexValidationFormat.Csv)
    
def load_into_triple_store(g: Graph) -> None:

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
            except Exception as e:
                logger.exception("Failed to update repository, rolling back transaction")
                if hasattr(e, "response") and e.response is not None:
                    logging.error("GraphDB response: %s", e.response.text)
                tx.rollback()
            else:
                tx.commit()
                logger.info("Repository updated successfully")

def main():
    files = load_files(config.ECODICES_DIRECTORY)
    g = Graph()
    bind_namespaces(g)
    try:
        for filename, file in files.items():
            logger.info(f"Processing manuscript: {filename}")
            doc = ManuscriptObject(NAMESPACES["ecodices"] + filename.removeprefix("record-"), file)
            doc.generate_rdf(g)
    except Exception as e:
        logger.exception("Error processing manuscripts")
        return

    load_entities(g)

    logger.info(f"Loaded {len(files)} XML files from {config.ECODICES_DIRECTORY}")

    results = validate_rdf(g)
    failed_results = [line for line in results.splitlines() if 'FAIL' in line]
    if len(failed_results) > 0:
        logger.error("RDF validation failed. Please check the output.csv file for details.")
        with open("output.csv", "w") as f:
            f.write("node,shape,status,details\n")
            for failed_result in failed_results:
                f.write(failed_result + "\n")
    else:
        logger.info("RDF validation passed.")
        logger.info("Loading knowledge graph into triple store...")
        #g.serialize(destination="ecodices.ttl", format="turtle")
        load_into_triple_store(g)

if __name__ == "__main__": main()