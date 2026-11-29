"""Validate configuration writes before changing records or scheduled jobs."""
import math


def bounded_integer(value, minimum, maximum):
    if isinstance(value, bool) or not isinstance(value, (int, str)):
        raise ValueError('Invalid integer')
    if isinstance(value, str) and not value.strip().isdigit():
        raise ValueError('Invalid integer')
    number = int(value)
    if not minimum <= number <= maximum:
        raise ValueError('Integer out of range')
    return number


def diagnostic_payload(value, partial=False):
    if not isinstance(value, dict) or not any(key in value for key in ('diag', 'id_cie10')):
        raise ValueError('Invalid diagnostic')
    result = {}
    for key, maximum in [('diag', 250), ('id_cie10', 20)]:
        if partial and key not in value:
            continue
        text = value.get(key)
        if not isinstance(text, str) or not 1 <= len(text.strip()) <= maximum:
            raise ValueError('Invalid diagnostic field')
        result[key] = text.strip().upper() if key == 'id_cie10' else text.strip()
    return result


def service_update_payload(value):
    if not isinstance(value, dict) or not value:
        raise ValueError('Invalid service')
    result = dict(value)
    for key, maximum in [('serv_cve', 40), ('serv_desc', 250)]:
        if key in value:
            text = value[key]
            if not isinstance(text, str) or not 1 <= len(text.strip()) <= maximum:
                raise ValueError('Invalid service field')
            result[key] = text.strip().upper() if key == 'serv_cve' else text.strip()
    for key in ['iva', 'serv_costo'] + [f'serv_costo{i}' for i in range(2, 9)]:
        if key not in value:
            continue
        number = value[key]
        if key != 'serv_costo' and (number is None or str(number).strip() == ''):
            number = 16 if key == 'iva' else 0
        if isinstance(number, bool) or number is None or str(number).strip() == '':
            raise ValueError('Invalid service amount')
        number = float(number)
        if not math.isfinite(number) or number < 0 or (key == 'iva' and number > 100):
            raise ValueError('Invalid service amount')
        result[key] = number
    if 'tipo' in value:
        result['tipo'] = bounded_integer(value['tipo'], 1, 5)
    if 'serv_activo' in value and value['serv_activo'] not in ('SI', 'NO'):
        raise ValueError('Invalid active status')
    return result


def automation_payload(value, collections):
    if not isinstance(value, dict) or not value:
        raise ValueError('Invalid automation')
    active = value.get('activo', False)
    selected = value.get('colecciones', [])
    if not isinstance(active, bool) or not isinstance(selected, list):
        raise ValueError('Invalid automation fields')
    if any(not isinstance(name, str) or name not in collections for name in selected):
        raise ValueError('Invalid collection')
    if active and not selected:
        raise ValueError('Select collections')
    kind = value.get('tipo', 'completa')
    format_name = value.get('formato', 'json')
    if format_name == 'excel':
        format_name = 'xlsx'
    if kind not in ('completa', 'incremental', 'diferencial') or format_name not in ('json', 'csv', 'xlsx', 'pdf'):
        raise ValueError('Invalid backup type or format')
    return {'activo': active, 'tipo': kind, 'formato': format_name,
            'intervalo': bounded_integer(value.get('intervalo', 1440), 5, 525600),
            'max_backups': bounded_integer(value.get('max_backups', 4), 1, 50),
            'colecciones': list(dict.fromkeys(selected))}
