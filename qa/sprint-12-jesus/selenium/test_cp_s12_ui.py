import json
import os
from pathlib import Path

import pytest
from axe_selenium_python import Axe
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC


def chrome(width, height):
    options = webdriver.ChromeOptions()
    options.add_argument("--headless=new")
    options.add_argument(f"--window-size={width},{height}")
    options.add_argument("--disable-gpu")
    options.add_argument("--no-sandbox")
    binary = os.getenv("CHROME_BINARY")
    if binary:
        options.binary_location = binary
    return webdriver.Chrome(options=options)


def login_url():
    return os.getenv("QA_URL", "https://ineo-web-qa.vercel.app/login")


@pytest.mark.ui
@pytest.mark.parametrize("width", [390, 1366])
def test_cp_s12_ui_03_teclado_y_vista(width, artifact_dirs):
    driver = chrome(width, 900)
    try:
        driver.get(login_url())
        user = WebDriverWait(driver, 30).until(
            EC.visibility_of_element_located((By.NAME, "ineo-login-username"))
        )
        password = driver.find_element(By.NAME, "ineo-login-password")
        assert user.get_attribute("aria-label") or user.get_attribute("placeholder") or user.get_attribute("id")
        assert password.get_attribute("aria-label") or password.get_attribute("placeholder") or password.get_attribute("id")
        user.click()
        user.send_keys(Keys.TAB)
        assert driver.switch_to.active_element == password
        viewport = driver.execute_script("return {w: innerWidth, sw: document.documentElement.scrollWidth}")
        assert viewport["sw"] <= viewport["w"] + 2, f"Desbordamiento horizontal: {viewport}"
        driver.save_screenshot(str(artifact_dirs["screenshots"] / f"CP-S12-UI-03-{width}px.png"))
    finally:
        driver.quit()


@pytest.mark.ui
def test_cp_s12_ui_05_errores_anunciables(artifact_dirs):
    driver = chrome(390, 900)
    try:
        driver.get(login_url())
        button = WebDriverWait(driver, 30).until(
            EC.element_to_be_clickable((By.XPATH, "//button[@type='submit' or contains(., 'Iniciar')]") )
        )
        axe = Axe(driver)
        axe.inject()
        results = axe.run()
        report = artifact_dirs["reports"] / "CP-S12-UI-05-axe.json"
        report.write_text(json.dumps(results, indent=2), encoding="utf-8")

        button.click()
        WebDriverWait(driver, 10).until(
            EC.visibility_of_element_located(
                (By.XPATH, "//*[contains(normalize-space(.), 'Por favor ingresa usuario y contraseña')]")
            )
        )
        driver.save_screenshot(
            str(artifact_dirs["screenshots"] / "CP-S12-UI-05-errors.png")
        )

        invalid_fields = driver.find_elements(
            By.CSS_SELECTOR,
            "input:invalid, select:invalid, textarea:invalid, [aria-invalid='true']",
        )
        live_messages = driver.find_elements(
            By.CSS_SELECTOR,
            "[role='alert'], [role='status'], [aria-live='assertive'], [aria-live='polite']",
        )

        if not invalid_fields and not live_messages:
            pytest.xfail(
                "Defecto conocido de accesibilidad: la aplicación muestra el mensaje "
                "de campos obligatorios, pero no expone input:invalid, aria-invalid, "
                "role=alert ni aria-live para lectores de pantalla."
            )

        for field in invalid_fields:
            field_id = field.get_attribute("id")
            has_label = bool(
                field.get_attribute("aria-label")
                or field.get_attribute("placeholder")
                or field.get_attribute("name")
                or (field_id and driver.find_elements(By.CSS_SELECTOR, f"label[for='{field_id}']"))
            )
            assert has_label, "Un campo inválido no tiene nombre accesible"

            described_by = field.get_attribute("aria-describedby")
            native_message = driver.execute_script(
                "return arguments[0].validationMessage || '';", field
            )
            related_message = bool(
                described_by
                and driver.find_elements(By.CSS_SELECTOR, "#" + described_by.replace(" ", ", #"))
            )
            assert native_message or related_message, (
                "El campo inválido no expone mensaje nativo ni aria-describedby"
            )
        serious = [v for v in results["violations"] if v.get("impact") in {"critical", "serious"}]
        assert not serious, f"axe-core encontró {len(serious)} violaciones críticas/serias"
    finally:
        driver.quit()
