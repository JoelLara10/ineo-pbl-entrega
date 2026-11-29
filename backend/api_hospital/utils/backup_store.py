"""Durable backup archives; local files are only a downloadable working copy."""
import shutil
import tempfile
from pathlib import Path

from gridfs import GridFS
from utils.database import get_db

ARCHIVE_BUCKET = 'backup_archives'
SETTINGS_COLLECTION = 'backup_configuration'
RESERVED_COLLECTIONS = {f'{ARCHIVE_BUCKET}.files', f'{ARCHIVE_BUCKET}.chunks', SETTINGS_COLLECTION}


def save_archive(path, metadata):
    database = get_db()
    storage = GridFS(database, collection=ARCHIVE_BUCKET)
    with path.open('rb') as source:
        archive_id = storage.put(source, filename=path.name, metadata=metadata)
    for previous in database[f'{ARCHIVE_BUCKET}.files'].find({'filename': path.name, '_id': {'$ne': archive_id}}, {'_id': 1}):
        storage.delete(previous['_id'])


def materialize_archive(path):
    database = get_db()
    archive = database[f'{ARCHIVE_BUCKET}.files'].find_one({'filename': path.name}, sort=[('uploadDate', -1)])
    if archive is None:
        return False
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = None
    try:
        with tempfile.NamedTemporaryFile(dir=path.parent, prefix='.backup-', suffix='.tmp', delete=False) as target:
            temporary = Path(target.name)
            with GridFS(database, collection=ARCHIVE_BUCKET).get(archive['_id']) as source:
                shutil.copyfileobj(source, target)
        temporary.replace(path)
    finally:
        if temporary is not None:
            temporary.unlink(missing_ok=True)
    return True


def archive_entries():
    entries = []
    for document in get_db()[f'{ARCHIVE_BUCKET}.files'].find({}, {'filename': 1, 'length': 1, 'metadata': 1, 'uploadDate': 1}):
        metadata = document.get('metadata') or {}
        entries.append({'filename': document['filename'], 'size': document['length'],
                        'date': metadata.get('created_at') or document['uploadDate'].isoformat(),
                        'automatic': bool(metadata.get('automatic')), 'type': metadata.get('type', 'completa'),
                        'format': metadata.get('format', 'json'), 'restorable': bool(metadata.get('restorable', True)),
                        'collections': metadata.get('collections', [])})
    return entries


def delete_archive(filename):
    database = get_db()
    storage = GridFS(database, collection=ARCHIVE_BUCKET)
    entries = list(database[f'{ARCHIVE_BUCKET}.files'].find({'filename': filename}, {'_id': 1}))
    for entry in entries:
        storage.delete(entry['_id'])
    return bool(entries)


def read_setting(name):
    document = get_db()[SETTINGS_COLLECTION].find_one({'_id': name})
    return document.get('value') if document else None


def write_setting(name, value):
    get_db()[SETTINGS_COLLECTION].replace_one({'_id': name}, {'_id': name, 'value': value}, upsert=True)
