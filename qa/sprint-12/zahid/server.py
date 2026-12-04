"""Start the candidate API with reproducible data in the dedicated QA database."""
import argparse
from datetime import datetime
import os
from pathlib import Path
import secrets
import sys

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / 'backend/api_hospital'))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--mongo-port', type=int, choices=[27121, 27122], required=True)
    args = parser.parse_args()
    os.environ.update(
        MONGO_URI=f'mongodb://127.0.0.1:{args.mongo_port}/',
        MONGO_DB='ineo_test_s12', SECRET_KEY=secrets.token_urlsafe(48),
        ENABLE_SCHEDULER='false', ANALYSIS_ENGINE='spark',
        CORS_ORIGINS='http://127.0.0.1:5111', LOGIN_MAX_ATTEMPTS='1000',
        SPARK_LOCAL_IP='127.0.0.1',
    )

    from pymongo import MongoClient
    from testing.seed import reset
    from app import create_app

    with MongoClient(os.environ['MONGO_URI'], serverSelectionTimeoutMS=5000) as client:
        db = client['ineo_test_s12']
        reset(db)
        db.atencion.update_many({}, {'$set': {'area': 'Ambulatorio'}})
        db.atencion.update_one({'id_atencion': 2}, {'$set': {'status': 'ABIERTA'}})
        db.fluid_balance.delete_many({})
        db.revoked_tokens.delete_many({})
        for index in range(1, 9):
            db.signos_vitales.update_one(
                {'id_atencion': index}, {'$set': {'fecha_registro': datetime(2026, 1, index)}})
    create_app().run(host='127.0.0.1', port=5110, threaded=True, debug=False, use_reloader=False)


if __name__ == '__main__':
    main()
