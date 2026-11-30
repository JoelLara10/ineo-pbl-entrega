"""PBL-32 browser campaign against a disposable React, Flask and MongoDB stack."""
from io import BytesIO
import json
import os
import re
from pathlib import Path
from urllib.error import HTTPError
from urllib.parse import urlsplit
from urllib.request import Request, urlopen

import pytest
from reportlab.pdfgen import canvas
from selenium import webdriver
from selenium.webdriver.common.action_chains import ActionChains
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait

WEB = os.getenv('PBL32_WEB', 'http://127.0.0.1:5173')
API = os.getenv('PBL32_API', 'http://127.0.0.1:5029/api/v1')
PASSWORD = 'Prueba-Sprint7!'
LOGIN = (By.NAME, 'ineo-login-username')


def request(path, token=None, *, method='GET', body=None, content_type='application/json'):
    headers = {'Accept': 'application/json'}
    if token:
        headers['Authorization'] = 'Bearer ' + token
    if body is not None:
        headers['Content-Type'] = content_type
    data = json.dumps(body).encode() if isinstance(body, dict) else body
    req = Request(API + path, data=data, headers=headers, method=method)
    try:
        with urlopen(req, timeout=15) as response:
            payload = response.read()
            if response.headers.get_content_type() == 'application/json':
                payload = json.loads(payload)
            return response.status, payload
    except HTTPError as exc:
        return exc.code, None


@pytest.fixture
def browser(request):
    for address in (WEB, API):
        target = urlsplit(address)
        assert target.scheme == 'http' and target.hostname in {'localhost', '127.0.0.1'}
    browser_name = os.getenv('PBL32_BROWSER', 'chrome')
    if browser_name == 'chrome':
        options = webdriver.ChromeOptions()
        options.add_argument('--headless=new')
        driver = webdriver.Chrome(options=options)
    else:
        assert browser_name == 'firefox'
        options = webdriver.FirefoxOptions()
        if not os.getenv('DISPLAY'):
            options.add_argument('-headless')
        options.enable_bidi = True
        options.set_preference('signon.rememberSignons', False)
        options.set_preference('signon.autofillForms', False)
        options.set_preference('signon.generation.enabled', False)
        driver = webdriver.Firefox(options=options)
    width = int(os.getenv('PBL32_WIDTH', '1366'))
    driver.set_window_size(max(width, 800), 1000)
    if browser_name == 'chrome':
        driver.execute_cdp_cmd('Emulation.setDeviceMetricsOverride', {
            'width': width, 'height': 950, 'deviceScaleFactor': 1, 'mobile': False,
        })
    else:
        context = driver.browsing_context.get_tree(max_depth=0)[0].context
        driver.browsing_context.set_viewport(context=context, viewport={'width': width, 'height': 950})
    assert driver.execute_script('return innerWidth') == width
    driver.set_page_load_timeout(30)
    folder = Path(os.getenv('PBL32_EVIDENCE', 'reports/pbl32'))
    folder.mkdir(parents=True, exist_ok=True)
    try:
        yield driver
    finally:
        name = re.sub(r'[^a-zA-Z0-9_.-]+', '_', request.node.name)
        driver.save_screenshot(str(folder / f'{name}.png'))
        (folder / f'{name}.json').write_text(json.dumps({
            'case': name,
            'sha': os.getenv('GITHUB_SHA'),
            'browser': browser_name,
            'version': driver.capabilities.get('browserVersion'),
            'viewport': driver.execute_script('return [innerWidth, innerHeight]'),
            'language': os.getenv('PBL32_LANGUAGE', 'es'),
        }), encoding='utf-8')
        driver.quit()


def login(browser, role):
    browser.get(WEB + '/login')
    wait = WebDriverWait(browser, 20)
    language = os.getenv('PBL32_LANGUAGE', 'es')
    toggle = (By.XPATH, f"//button[normalize-space(.)='{language.upper()}']")
    WebDriverWait(browser, 30).until(EC.element_to_be_clickable(toggle)).click()
    placeholder = {'es': 'Usuario', 'en': 'Username'}[language]
    WebDriverWait(browser, 15).until(
        lambda driver: driver.find_element(*LOGIN).get_attribute('placeholder') == placeholder)
    username = wait.until(lambda driver: driver.find_element(*LOGIN))
    assert username.get_attribute('placeholder') == {'es': 'Usuario', 'en': 'Username'}[language]
    username.send_keys(role + '.test')
    browser.find_element(By.CSS_SELECTOR, 'input[type=password]').send_keys(PASSWORD, Keys.ENTER)
    return wait.until(lambda driver: driver.execute_script("return localStorage.getItem('@ineo_token')"))


@pytest.mark.parametrize('role,allowed,api_path', [
    ('admin', '/admin/spark', '/spark/overview'),
    ('medico', '/medico', '/appointments/1/diagnosis'),
    ('enfermeria', '/enfermeria', '/appointments/1/nursing-assessment'),
    ('estudios', '/estudios', '/studies/counts'),
])
def test_cp_s12_ui_01_roles(browser, role, allowed, api_path):
    token = login(browser, role)
    browser.get(WEB + allowed)
    WebDriverWait(browser, 20).until(lambda driver: driver.find_elements(By.CSS_SELECTOR, 'main h1, main h2, h1, h2'))
    assert urlsplit(browser.current_url).path == allowed
    folder = Path(os.getenv('PBL32_EVIDENCE', 'reports/pbl32'))
    assert browser.save_screenshot(str(folder / f'role-{role}-allowed.png'))
    assert request(api_path, token)[0] == 200
    assert request(api_path)[0] == 401
    if role != 'admin':
        browser.get(WEB + '/admin/spark')
        WebDriverWait(browser, 20).until(lambda driver: urlsplit(driver.current_url).path == '/')
        assert request('/spark/overview', token)[0] == 403
    else:
        assert request('/spark/overview', token)[0] == 200
    browser.delete_all_cookies()
    browser.execute_script('localStorage.clear(); sessionStorage.clear();')
    browser.get(WEB + allowed)
    WebDriverWait(browser, 20).until(lambda driver: driver.find_elements(*LOGIN))
    assert urlsplit(browser.current_url).path == '/login'


def test_cp_s12_ui_02_persistence(browser):
    admin = login(browser, 'admin')
    status, _ = request('/gestion-pacientes/2', admin, method='PUT',
                              body={'area': 'PRUEBA', 'motivo': 'Consulta sintética',
                                    'especialidad': 'Oftalmologia'})
    assert status == 200
    status, stored_patient = request('/gestion-pacientes/2', admin)
    assert status == 200
    assert stored_patient['activeAppointment']['status'] == 'ABIERTA'
    browser.execute_script('localStorage.clear(); sessionStorage.clear();')
    medical = login(browser, 'medico')
    path = '/appointments/1/diagnosis'
    assert request(path, medical, method='POST', body={})[0] == 400
    assert request(path, medical, method='POST', body={'diagnostico_principal': 'PBL32 SINTETICO'})[0] == 200
    browser.get(WEB + '/medico/paciente/1/1')
    browser.refresh()
    assert request(path, medical)[1]['diagnostico_principal'] == 'PBL32 SINTETICO'
    browser.execute_script('localStorage.clear(); sessionStorage.clear();')
    studies = login(browser, 'estudios')
    assert request(path, studies, method='POST', body={'diagnostico_principal': 'DENEGADO'})[0] == 403
    browser.get(WEB + '/estudios')
    browser.refresh()
    assert request('/studies/counts', studies)[1]['total'] == 1
    assert request('/exams/1/info', studies)[0] == 200
    marker = 'pbl32-synthetic-boundary'
    stream = BytesIO()
    pdf = canvas.Canvas(stream)
    pdf.drawString(72, 720, 'PBL32 synthetic study result')
    pdf.save()
    file_data = stream.getvalue()
    body = (
        f'--{marker}\r\nContent-Disposition: form-data; name="archivos"; filename="pbl32.pdf"\r\n'
        'Content-Type: application/pdf\r\n\r\n'
    ).encode() + file_data + (
        f'\r\n--{marker}\r\nContent-Disposition: form-data; name="type"\r\n\r\n'
        f'LABORATORIO\r\n--{marker}--\r\n'
    ).encode()
    status, _ = request('/exams/1/results/upload', studies, method='POST', body=body,
                        content_type=f'multipart/form-data; boundary={marker}')
    assert status == 200
    browser.refresh()
    assert request('/studies/counts', studies)[1]['total'] == 0
    status, files = request('/exams/1/files?type=LABORATORIO', studies)
    assert status == 200 and len(files) == 1
    assert request(files[0]['url'].removeprefix('/api/v1'), studies) == (200, file_data)


def test_cp_s12_ui_03_04_keyboard_and_language(browser):
    browser.get(WEB + '/login')
    language = os.getenv('PBL32_LANGUAGE', 'es')
    toggle = (By.XPATH, f"//button[normalize-space(.)='{language.upper()}']")
    WebDriverWait(browser, 30).until(EC.element_to_be_clickable(toggle)).click()
    placeholder = {'es': 'Usuario', 'en': 'Username'}[language]
    WebDriverWait(browser, 15).until(
        lambda driver: driver.find_element(*LOGIN).get_attribute('placeholder') == placeholder)
    assert browser.find_element(*LOGIN).get_attribute('placeholder') == (
        'Usuario' if language == 'es' else 'Username')
    ActionChains(browser).send_keys(Keys.TAB).perform()
    expected = {'ineo-login-username', 'ineo-login-password'}
    observed = set()
    for _ in range(10):
        focused = browser.switch_to.active_element
        name = focused.get_attribute('name')
        if name in expected:
            observed.add(name)
            assert browser.execute_script("""
                const r = arguments[0].getBoundingClientRect();
                return r.width > 0 && r.left >= 0 && r.right <= innerWidth;
            """, focused)
            WebDriverWait(browser, 3).until(lambda driver: driver.execute_script("""
                const group = arguments[0].parentElement;
                return group.classList.contains('input-group-focused') &&
                    getComputedStyle(group).boxShadow !== 'none';
            """, focused), message=f'No hay indicador de foco para {name}')
        ActionChains(browser).send_keys(Keys.TAB).perform()
    assert observed == expected



@pytest.mark.parametrize('endpoint,route,payload', [
    ('nursing-assessment', 'valoracion', {
        'estado_general': 'Estable', 'dolor': '2', 'movilidad': 'Independiente',
        'riesgo_caidas': 'Bajo', 'riesgo_upp': 'Bajo',
    }),
    ('fluid-balance', 'balance-hidrico', {'ingresos_orales': 200, 'egresos_orina': 100}),
    ('nursing-care', 'cuidados', {
        'diagnostico_enfermeria': 'Registro sintético', 'objetivos': 'Caso PBL-32',
        'intervenciones': 'Datos de prueba', 'estado': 'EN_PROCESO',
    }),
])
def test_cp_s12_uat_01_nursing(browser, endpoint, route, payload):
    token = login(browser, 'enfermeria')
    browser.get(WEB + '/enfermeria/paciente/1/1')
    labels = {
        'es': {'valoracion': 'Valoración', 'balance-hidrico': 'Balance', 'cuidados': 'Cuidados'},
        'en': {'valoracion': 'Assessment', 'balance-hidrico': 'Balance', 'cuidados': 'Care'},
    }
    word = labels[os.getenv('PBL32_LANGUAGE', 'es')][route]
    target = (By.XPATH, f"//section//button[strong[contains(normalize-space(.), '{word}')]]")
    action = WebDriverWait(browser, 20).until(EC.element_to_be_clickable(target))
    browser.execute_script("arguments[0].scrollIntoView({block: 'center'})", action)
    action.click()
    WebDriverWait(browser, 20).until(lambda driver: urlsplit(driver.current_url).path.endswith('/' + route))
    path = '/appointments/1/' + endpoint
    assert request('/appointments/4/' + endpoint, token, method='POST', body=payload)[0] == 409
    before = request(path, token)[1]
    assert request(path, token, method='POST', body=payload)[0] == 201
    browser.refresh()
    status, history = request(path, token)
    assert status == 200 and len(history) == len(before) + 1
    records = [record['valoracion'] for record in history] if route == 'valoracion' else history
    assert any(all(record.get(key) == value for key, value in payload.items()) for record in records)


def test_cp_s12_uat_02_analytics(browser):
    token = login(browser, 'admin')
    browser.get(WEB + '/admin/spark/analytics')
    base = '/spark/'
    filters = {'area': 'PRUEBA', 'start_date': '2026-01-05', 'end_date': '2026-01-08',
               'compare_previous': True}
    assert request(base + 'run/analytics', token, method='POST', body=filters)[0] == 202
    WebDriverWait(browser, 30).until(
        lambda _: request(base + 'status/analytics', token)[1]['state'] == 'completed')
    browser.refresh()
    status, result = request(base + 'analytics', token)
    assert status == 200 and result['available']
    comparison = result['comparison']
    assert (comparison['current'], comparison['previous'], comparison['change_percent']) == (4, 4, 0)
    WebDriverWait(browser, 20).until(
        lambda driver: driver.find_elements(By.CSS_SELECTOR, '.analysis-export-actions button'))







