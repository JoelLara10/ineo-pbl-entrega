"""Extend the standard seed in the dedicated, loopback Sprint 12 database."""
import os
from urllib.parse import urlsplit

from pymongo import MongoClient
from testing.seed import main as seed


def main():
    uri = os.environ['MONGO_URI']
    name = os.environ['MONGO_DB']
    if urlsplit(uri).hostname != '127.0.0.1' or name != 'ineo_test_s12':
        raise SystemExit('Only the isolated Sprint 12 database is supported')
    seed()
    with MongoClient(uri, serverSelectionTimeoutMS=3000) as mongo:
        db = mongo[name]
        db.examenes.replace_one({'id_examen': 1}, {'id_examen': 1, 'id_atencion': 1}, upsert=True)
        db.counters.update_one({'_id': 'atencion_id_atencion'}, {'$set': {'seq': 8}}, upsert=True)


if __name__ == '__main__':
    main()

