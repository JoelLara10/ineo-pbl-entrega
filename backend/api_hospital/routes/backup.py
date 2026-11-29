from utils.config_validation import automation_payload, bounded_integer
import os

from flask import Blueprint, jsonify, request, send_file
from middleware.auth_middleware import role_required, token_required
from scheduler.jobs import configure_backup_job
from utils.backups import (
    BACKUP_DIR,
    archived_backup_path,
    VALID_FORMATS,
    VALID_TYPES,
    RestoreError,
    cargar_config_automatizacion,
    check_db_health,
    eliminar_backup,
    guardar_config_automatizacion,
    limpiar_backups,
    list_backups,
    obtener_colecciones,
    realizar_backup,
    restaurar_backup,
)

backup_bp = Blueprint('backup', __name__, url_prefix='/backup')


@backup_bp.route('', methods=['GET'])
@token_required
@role_required('admin')
def get_backups():
    return jsonify(list_backups()), 200


@backup_bp.route('/collections', methods=['GET'])
@token_required
@role_required('admin')
def get_collections():
    return jsonify(obtener_colecciones()), 200


@backup_bp.route('/create', methods=['POST'])
@token_required
@role_required('admin')
def create_backup():
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        return jsonify({'error': 'Solicitud de respaldo inválida'}), 400
    tipo = data.get('tipo', 'completa')
    formato = data.get('formato', 'json')
    collections = data.get('colecciones')
    try:
        backup_file = realizar_backup(tipo=tipo, formato=formato, colecciones=collections)
        if not backup_file:
            return jsonify({
                'message': 'No hay cambios nuevos para incluir en este respaldo',
                'file': None,
            }), 200
        return jsonify({
            'message': 'Respaldo creado correctamente',
            'file': os.path.basename(backup_file),
        }), 201
    except (ValueError, OSError) as exc:
        return jsonify({'error': 'Solicitud de respaldo inválida'}), 400


@backup_bp.route('/restore', methods=['POST'])
@token_required
@role_required('admin')
def restore_backup():
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        return jsonify({'error': 'Solicitud de respaldo inválida'}), 400
    filename = data.get('filename')
    if not isinstance(filename, str) or not filename:
        return jsonify({'error': 'Selecciona un respaldo'}), 400
    try:
        restored = restaurar_backup(filename)
        return jsonify({
            'message': 'Restauración completada correctamente',
            'collections': restored,
        }), 200
    except FileNotFoundError as exc:
        return jsonify({'error': 'Solicitud de respaldo inválida'}), 404
    except RestoreError as exc:
        return jsonify({
            'error': 'No se pudieron restaurar todas las colecciones',
            'collections': exc.restored,
            'failed_collections': exc.failed,
        }), 409
    except (ValueError, OSError) as exc:
        return jsonify({'error': 'Solicitud de respaldo inválida'}), 400


@backup_bp.route('/download/<path:filename>', methods=['GET'])
@token_required
@role_required('admin')
def download_backup(filename):
    try:
        backup_path = archived_backup_path(filename)
        if not backup_path.is_file():
            return jsonify({'error': 'Archivo no encontrado'}), 404
        return send_file(backup_path, as_attachment=True, download_name=backup_path.name)
    except (OSError, ValueError):
        return jsonify({'error': 'Archivo no encontrado'}), 404


@backup_bp.route('/<path:filename>', methods=['DELETE'])
@token_required
@role_required('admin')
def delete_backup(filename):
    try:
        eliminar_backup(filename)
        return jsonify({'message': 'Respaldo eliminado'}), 200
    except FileNotFoundError as exc:
        return jsonify({'error': 'Solicitud de respaldo inválida'}), 404
    except (ValueError, OSError) as exc:
        return jsonify({'error': 'Solicitud de respaldo inválida'}), 400


@backup_bp.route('/clean', methods=['POST'])
@token_required
@role_required('admin')
def clean_backups():
    data = request.get_json(silent=True)
    try:
        if not isinstance(data, dict):
            raise ValueError('Invalid request')
        keep = bounded_integer(data.get('keep', 4), 1, 50)
    except ValueError:
        return jsonify({'error': 'Retención de respaldos inválida'}), 400
    limpiar_backups(keep)
    return jsonify({'message': 'Respaldos antiguos eliminados'}), 200


@backup_bp.route('/automation', methods=['GET'])
@token_required
@role_required('admin')
def get_automation():
    return jsonify(cargar_config_automatizacion()), 200


@backup_bp.route('/automation', methods=['PUT'])
@token_required
@role_required('admin')
def update_automation():
    try:
        config = automation_payload(request.get_json(silent=True), obtener_colecciones())
        guardar_config_automatizacion(config)
        configure_backup_job(config)
        return jsonify(config), 200
    except (ValueError, TypeError) as exc:
        return jsonify({'error': 'Solicitud de respaldo inválida'}), 400


@backup_bp.route('/health', methods=['GET'])
@token_required
def health_check():
    return jsonify(check_db_health()), 200
