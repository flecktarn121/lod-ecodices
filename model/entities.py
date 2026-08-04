import csv
import hashlib
import os
import re
import unicodedata
import xml.etree.ElementTree as ET

from rdflib import Graph
from model.actor import Actor
from model.author import Author
from model.location import Location
from namespaces import NAMESPACES


class SingletonMeta(type):
    """
    The Singleton class can be implemented in different ways in Python. Some
    possible methods include: base class, decorator, metaclass. We will use the
    metaclass because it is best suited for this purpose.
    """

    _instances = {}

    def __call__(cls, *args, **kwargs):
        """
        Possible changes to the value of the `__init__` argument do not affect
        the returned instance.
        """
        if cls not in cls._instances:
            instance = super().__call__(*args, **kwargs)
            cls._instances[cls] = instance
        return cls._instances[cls]

class Entities(metaclass=SingletonMeta):
    def __init__(self, g: Graph = None):
        self.rdf_graph = g 
        self.people: dict[str, Author] = {}
        self.provenance: dict[str, Actor] = {}
        self.locations: dict[str, Location] = {}
        self._load_lod("entities")

    def _normalize_entity_name(self, name: str) -> str:
        name = name.strip().lower()
        name = unicodedata.normalize("NFKD", name)
        name = "".join(char for char in name if not unicodedata.combining(char))
        name = re.sub(r"[^a-z0-9]+", "-", name)
        name = re.sub(r"-+", "-", name).strip("-")
        return name
    
    def normalize_uri(self, uri: str) -> str:
        uri = uri.replace("https://", "http://")
        if uri.startswith("http://www.wikidata.org/wiki/"):
            return uri.replace("http://www.wikidata.org/wiki/", NAMESPACES["wd"])
        if uri.startswith("http://viaf.org/en/viaf/"):
            return uri.replace("http://viaf.org/en/viaf/", NAMESPACES["viaf"])
        return uri

    def _build_entity_uri(self, name: str, base: str = NAMESPACES["ecodices"]) -> str:
        slug = self._normalize_entity_name(name)
        digest = hashlib.sha1(name.encode("utf-8")).hexdigest()[:8]
        return f"{base}{slug}-{digest}"


    def _load_lod(self, directory: str) -> None:
        for filename in os.listdir(directory):
            if filename.endswith(".csv"):
                filepath = os.path.join(directory, filename)
                with open(filepath, "r") as f:
                    reader = csv.DictReader(f)
                    if 'plaatsen' in filename.lower():
                        self._process_places(reader)
                    if 'persoonsnamen' in filename.lower() or 'personen' in filename.lower():
                        self._process_people(reader)
                    if 'provenance' in filename.lower():
                        self._process_provenance(reader)

    def _process_places(self, data: dict) -> None:
        for row in data:
            if row['Plaats']:
                name = row['Plaats']
                uri = row['URI'] 
                uri = self.normalize_uri(uri)
                location = Location(self._build_entity_uri(name=name, base=NAMESPACES["locations"]))
                location.is_lod = True
                location.label = name
                if uri:
                    location.place_uris.append(uri)
                    self.locations[uri] = location

    def _process_people(self, data: dict) -> None:
        for row in data:
            if row['Persoonsnaam (auteur)']:
                name = row['Persoonsnaam (auteur)']
                uri_viaf = row['URI-VIAF'] if 'URI-VIAF' in row else None
                uri_wiki = row['URI-WIKI'] if 'URI-WIKI' in row else None
                person = Author(self._build_entity_uri(name, base=NAMESPACES["persons"]))
                person.name = name
                person.is_lod = True
                if uri_viaf:
                    uri_viaf = self.normalize_uri(uri_viaf)
                    person.uris.append(uri_viaf)
                    self.people[uri_viaf] = person
                if uri_wiki:
                    uri_wiki = self.normalize_uri(uri_wiki)
                    person.uris.append(uri_wiki)
                    self.people[uri_wiki] = person
    
    def _process_provenance(self, data: dict) -> None:
        for row in data:
            self._process_provenance_pair(row, "Provenance", "URI")
            self._process_provenance_pair(row, "Provenance & Acquisitie1", "URI1")
            self._process_provenance_pair(row, "Provenance & Acquisitie2", "URI2")

    def _process_provenance_pair(self, row: dict, name_key: str, uri_key: str) -> None:
        name_value = (row.get(name_key) or "").strip()
        uri_value = (row.get(uri_key) or "").strip()

        if not name_value or not uri_value:
            return

        names = [name.strip() for name in name_value.split(";") if name.strip()]
        uris = [self.normalize_uri(uri.strip()) for uri in uri_value.split(";") if uri.strip()]

        for name, uri in zip(names, uris):
            if uri in self.people or uri in self.locations:
                continue

            actor = Actor(self._build_entity_uri(name, base=NAMESPACES["provenance"]))
            actor.name = name
            actor.is_lod = True
            actor.uris.append(uri)
            self.provenance[uri] = actor

    def get_location(self, element: ET.Element) -> Location:
        if element is None: return None

        for place_uri in element.findall(".//cmdp:placeUri", namespaces=NAMESPACES) + element.findall(".//cmdp:personUri", namespaces=NAMESPACES) + element.findall(".//cmdp:provenanceUri", namespaces=NAMESPACES):
            uri = self.normalize_uri(place_uri.text)
            if uri in self.locations:
                return self.locations[uri]
        
        return None

    def get_person(self, element: ET.Element) -> Author:
        if element is None: return None

        for person_uri in element.findall(".//cmdp:uri", namespaces=NAMESPACES) + element.findall(".//cmdp:personUri", namespaces=NAMESPACES):
            uri = self.normalize_uri(person_uri.text)
            if uri in self.people:
                return self.people[uri]
        return None
    
    def get_provenance(self, element: ET.Element) -> Actor:
        if element is None: return None

        for prov_uri in element.findall(".//cmdp:personUri", namespaces=NAMESPACES):
            uri = self.normalize_uri(prov_uri.text)
            if uri in self.provenance:
                return self.provenance[uri]
        
        # Might be a person present in the person entities, we get it and transform it into an Actor
        person = self.get_person(element)
        if person:
            actor = Actor(person.identifier)
            actor.name = person.name
            actor.is_lod = True
            actor.uris = person.uris
            return actor
        
        location = self.get_location(element)
        if location:
            actor = Actor(location.identifier)
            actor.name = location.label
            actor.is_lod = True
            actor.uris = location.place_uris
            return actor
        return None
