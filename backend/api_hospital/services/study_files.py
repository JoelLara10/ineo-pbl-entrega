"""Persist clinical attachments alongside their records, independent of local disk."""
from io import BytesIO
import mimetypes

from flask import send_file
from gridfs import GridFS
from utils.database import get_db


def store_study_file(exam_id, filename, upload):
    stream = getattr(upload, 'stream', upload)
    stream.seek(0)
    return GridFS(get_db(), collection='study_files').put(
        stream, filename=filename,
        contentType=mimetypes.guess_type(filename)[0] or 'application/octet-stream',
        metadata={'id_examen': exam_id, 'mime_type': mimetypes.guess_type(filename)[0] or 'application/octet-stream'})


def read_study_file(exam_id, filename):
    return GridFS(get_db(), collection='study_files').find_one({
        'filename': filename, 'metadata.id_examen': exam_id})


def delete_study_file(exam_id, filename):
    storage = GridFS(get_db(), collection='study_files')
    for stored in storage.find({'filename': filename, 'metadata.id_examen': exam_id}):
        storage.delete(stored._id)


def study_file_response(stored):
    mime_type = (stored.metadata or {}).get('mime_type') or mimetypes.guess_type(stored.filename)[0]
    return send_file(BytesIO(stored.read()), mimetype=mime_type,
                     download_name=stored.filename, as_attachment=False)
