"""Validate every attachment before any clinical file or record is changed."""
from pathlib import Path

MAX_FILE_SIZE = 25 * 1024 * 1024
MAX_FILES = 10


def validate_study_upload(files, observations=''):
    if not isinstance(observations, str) or len(observations) > 2000:
        raise ValueError('Las observaciones deben tener como máximo 2000 caracteres.')
    if len(files) > MAX_FILES:
        raise ValueError('Selecciona como máximo 10 archivos.')
    for file in files:
        extension = Path(file.filename or '').suffix.lower()
        if extension not in {'.pdf', '.png', '.jpg', '.jpeg'}:
            raise ValueError('Solo se permiten archivos PDF, PNG o JPEG.')
        position = file.stream.tell()
        file.stream.seek(0, 2)
        size = file.stream.tell()
        file.stream.seek(0)
        signature = file.stream.read(8)
        file.stream.seek(position)
        if not 0 < size <= MAX_FILE_SIZE:
            raise ValueError('Cada archivo debe contener datos y pesar como máximo 25 MB.')
        valid = (extension == '.pdf' and signature.startswith(b'%PDF-')
                 or extension == '.png' and signature == b'\x89PNG\r\n\x1a\n'
                 or extension in {'.jpg', '.jpeg'} and signature.startswith(b'\xff\xd8\xff'))
        if not valid:
            raise ValueError('El contenido del archivo no corresponde a su formato.')
