from datetime import datetime, timezone
import pytest
from bson import ObjectId
from middleware.auth_middleware import generate_token

PDFS = [('vital-signs',71),('medical-note',72),('diagnosis',73),('prescription',74),('lab',75),('imaging',76)]

@pytest.fixture
def clinical_pdfs(isolated_database):
    db=isolated_database
    doctor=ObjectId('000000000000000000000002')
    now=datetime.now(timezone.utc)
    common={'id_atencion':1,'id_medico':doctor,'fecha_registro':now}
    db.signos_vitales.update_one({'id_atencion':1},{'$set':{'id_signos':71,'fecha_registro':now}})
    db.notas_medicas.insert_one({**common,'id_nota':72,'subjetivo':'QA SINTETICO','objetivo':'QA','analisis':'QA','plan':'QA'})
    db.diagnosticos.insert_one({**common,'id_diagnostico':73,'diagnostico_principal':'QA SINTETICO','diagnosticos_secundarios':'','observaciones':''})
    db.recetas.insert_one({**common,'id_receta':74,'medicamentos':[{'medicamento':'QA NO ADMINISTRAR','dosis':'QA','frecuencia':'QA','duracion':'QA','indicaciones':'QA'}]})
    for kind,identifier in [('LABORATORIO',75),('GABINETE',76)]:
        db.examenes.insert_one({**common,'id_examen':identifier,'fecha':now,'tipo':kind,'estado':'PENDIENTE','observaciones':'QA SIN USO CLINICO'})
        db.examenes_det.insert_one({'id_examen':identifier,'id_catalogo':1,'nombre_examen':'QA SINTETICO','tipo':kind,'cantidad':1,'precio':0,'subtotal':0,'estado':'PENDIENTE'})
    return generate_token(str(doctor),'medico.test','medico')

@pytest.mark.parametrize('kind,identifier',PDFS)
@pytest.mark.parametrize('mode',['bearer','legacy'])
def test_pdf_downloads_with_header_and_existing_mobile_token(client,clinical_pdfs,kind,identifier,mode):
    headers={'Authorization':'Bearer '+clinical_pdfs} if mode=='bearer' else {}
    query={'id_atencion':1}
    if mode=='legacy': query['token']=clinical_pdfs
    response=client.get(f'/api/v1/pdf/{kind}/{identifier}',headers=headers,query_string=query)
    assert response.status_code==200
    assert response.mimetype=='application/pdf'
    assert response.data.startswith(b'%PDF')

@pytest.mark.parametrize('kind,identifier',PDFS)
def test_pdf_requires_session(client,kind,identifier):
    assert client.get(f'/api/v1/pdf/{kind}/{identifier}?id_atencion=1').status_code==401

@pytest.mark.parametrize('kind,identifier',PDFS)
def test_pdf_never_crosses_attention(client,clinical_pdfs,kind,identifier):
    response=client.get(f'/api/v1/pdf/{kind}/{identifier}?id_atencion=3',headers={'Authorization':'Bearer '+clinical_pdfs})
    assert response.status_code==404

@pytest.mark.parametrize('kind,identifier',PDFS)
def test_pdf_rejects_disabled_account_even_with_old_token(client,isolated_database,clinical_pdfs,kind,identifier):
    isolated_database.users.update_one({'_id':ObjectId('000000000000000000000002')},{'$set':{'activo':False}})
    assert client.get(f'/api/v1/pdf/{kind}/{identifier}?id_atencion=1&token={clinical_pdfs}').status_code==401

@pytest.mark.parametrize('kind,identifier',PDFS)
def test_pdf_requires_attention(client,clinical_pdfs,kind,identifier):
    assert client.get(f'/api/v1/pdf/{kind}/{identifier}',headers={'Authorization':'Bearer '+clinical_pdfs}).status_code==400
