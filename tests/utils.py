"""
Módulo de utilidades para pruebas automatizadas con Selenium.
Contiene funciones auxiliares para reutilizar en diferentes pruebas.
"""

import time
import random
import string
import os
import sys
from datetime import datetime
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException, NoSuchElementException

# ============================================================================
# FUNCIONES PARA GENERAR DATOS DE PRUEBA
# ============================================================================

def generate_unique_username(prefix="user"):
    """
    Genera un nombre de usuario único con timestamp.
    
    Args:
        prefix (str): Prefijo para el nombre de usuario.
        
    Returns:
        str: Nombre de usuario único.
    """
    timestamp = int(time.time())
    random_str = ''.join(random.choices(string.ascii_lowercase + string.digits, k=4))
    return f"{prefix}_{timestamp}_{random_str}"

def generate_unique_email(prefix="test"):
    """
    Genera un email único con timestamp.
    
    Args:
        prefix (str): Prefijo para el email.
        
    Returns:
        str: Email único.
    """
    timestamp = int(time.time())
    random_str = ''.join(random.choices(string.ascii_lowercase + string.digits, k=4))
    return f"{prefix}_{timestamp}_{random_str}@example.com"

def generate_unique_contact_name(prefix="Contacto"):
    """
    Genera un nombre de contacto único.
    
    Args:
        prefix (str): Prefijo para el nombre.
        
    Returns:
        str: Nombre de contacto único.
    """
    timestamp = int(time.time())
    random_str = ''.join(random.choices(string.ascii_lowercase, k=6))
    return f"{prefix} {timestamp} {random_str}"

def generate_phone_number():
    """
    Genera un número de teléfono dominicano válido.
    
    Returns:
        str: Número de teléfono.
    """
    area_codes = ["809", "829", "849"]
    area_code = random.choice(area_codes)
    number = ''.join(random.choices(string.digits, k=7))
    return f"{area_code}{number}"

# ============================================================================
# FUNCIONES DE ESPERA (WAIT)
# ============================================================================

def wait_for_element(driver, locator_type, locator_value, timeout=10):
    """
    Espera a que un elemento esté presente en la página.
    
    Args:
        driver: Instancia del WebDriver.
        locator_type: Tipo de localizador (By.ID, By.CSS_SELECTOR, etc.).
        locator_value: Valor del localizador.
        timeout (int): Tiempo máximo de espera en segundos.
        
    Returns:
        WebElement: Elemento encontrado.
        
    Raises:
        TimeoutException: Si el elemento no aparece en el tiempo especificado.
    """
    return WebDriverWait(driver, timeout).until(
        EC.presence_of_element_located((locator_type, locator_value))
    )

def wait_for_element_visible(driver, locator_type, locator_value, timeout=10):
    """
    Espera a que un elemento sea visible en la página.
    
    Args:
        driver: Instancia del WebDriver.
        locator_type: Tipo de localizador.
        locator_value: Valor del localizador.
        timeout (int): Tiempo máximo de espera en segundos.
        
    Returns:
        WebElement: Elemento visible.
    """
    return WebDriverWait(driver, timeout).until(
        EC.visibility_of_element_located((locator_type, locator_value))
    )

def wait_for_element_clickable(driver, locator_type, locator_value, timeout=10):
    """
    Espera a que un elemento sea clickable.
    
    Args:
        driver: Instancia del WebDriver.
        locator_type: Tipo de localizador.
        locator_value: Valor del localizador.
        timeout (int): Tiempo máximo de espera en segundos.
        
    Returns:
        WebElement: Elemento clickable.
    """
    return WebDriverWait(driver, timeout).until(
        EC.element_to_be_clickable((locator_type, locator_value))
    )

def wait_for_url_contains(driver, url_part, timeout=10):
    """
    Espera a que la URL actual contenga una parte específica.
    
    Args:
        driver: Instancia del WebDriver.
        url_part (str): Parte de la URL a verificar.
        timeout (int): Tiempo máximo de espera en segundos.
        
    Returns:
        bool: True si la URL contiene la parte especificada.
    """
    return WebDriverWait(driver, timeout).until(
        EC.url_contains(url_part)
    )

def wait_for_alert(driver, timeout=10):
    """
    Espera a que aparezca una alerta JavaScript.
    
    Args:
        driver: Instancia del WebDriver.
        timeout (int): Tiempo máximo de espera en segundos.
        
    Returns:
        Alert: Objeto de alerta.
    """
    return WebDriverWait(driver, timeout).until(
        EC.alert_is_present()
    )

# ============================================================================
# FUNCIONES DE VERIFICACIÓN
# ============================================================================

def is_element_present(driver, locator_type, locator_value):
    """
    Verifica si un elemento está presente en la página.
    
    Args:
        driver: Instancia del WebDriver.
        locator_type: Tipo de localizador.
        locator_value: Valor del localizador.
        
    Returns:
        bool: True si el elemento está presente, False en caso contrario.
    """
    try:
        driver.find_element(locator_type, locator_value)
        return True
    except NoSuchElementException:
        return False

def is_element_visible(driver, locator_type, locator_value):
    """
    Verifica si un elemento es visible en la página.
    
    Args:
        driver: Instancia del WebDriver.
        locator_type: Tipo de localizador.
        locator_value: Valor del localizador.
        
    Returns:
        bool: True si el elemento es visible, False en caso contrario.
    """
    try:
        element = driver.find_element(locator_type, locator_value)
        return element.is_displayed()
    except NoSuchElementException:
        return False

def get_alert_messages(driver):
    """
    Obtiene todos los mensajes de alerta (success, danger, warning, info).
    
    Args:
        driver: Instancia del WebDriver.
        
    Returns:
        dict: Diccionario con tipos de alerta y sus mensajes.
    """
    messages = {}
    alert_types = ["success", "danger", "warning", "info"]
    
    for alert_type in alert_types:
        try:
            elements = driver.find_elements(By.CLASS_NAME, f"alert-{alert_type}")
            if elements:
                messages[alert_type] = [el.text for el in elements]
        except:
            continue
    
    return messages

def get_current_url_without_params(driver):
    """
    Obtiene la URL actual sin parámetros de consulta.
    
    Args:
        driver: Instancia del WebDriver.
        
    Returns:
        str: URL sin parámetros.
    """
    current_url = driver.current_url
    return current_url.split('?')[0] if '?' in current_url else current_url

# ============================================================================
# FUNCIONES DE INTERACCIÓN
# ============================================================================

def login(driver, base_url, username="demo", password="demo123"):
    """
    Inicia sesión en la aplicación.
    
    Args:
        driver: Instancia del WebDriver.
        base_url (str): URL base de la aplicación.
        username (str): Nombre de usuario.
        password (str): Contraseña.
        
    Returns:
        driver: La misma instancia del WebDriver.
    """
    driver.get(f"{base_url}/login")
    
    driver.find_element(By.ID, "username").send_keys(username)
    driver.find_element(By.ID, "password").send_keys(password)
    driver.find_element(By.CSS_SELECTOR, "button[type='submit']").click()
    
    # Esperar a que el login se complete
    wait_for_url_contains(driver, "/contacts")
    return driver

def logout(driver, base_url):
    """
    Cierra sesión en la aplicación.
    
    Args:
        driver: Instancia del WebDriver.
        base_url (str): URL base de la aplicación.
        
    Returns:
        driver: La misma instancia del WebDriver.
    """
    try:
        logout_link = driver.find_element(By.LINK_TEXT, "Cerrar Sesión")
        logout_link.click()
        
        # Esperar a que se redirija a login
        wait_for_url_contains(driver, "/login")
    except NoSuchElementException:
        # Si no encuentra el enlace, navegar directamente a /logout
        driver.get(f"{base_url}/logout")
    
    return driver

def create_contact(driver, base_url, contact_data):
    """
    Crea un nuevo contacto.
    
    Args:
        driver: Instancia del WebDriver.
        base_url (str): URL base de la aplicación.
        contact_data (dict): Diccionario con datos del contacto.
            Debe contener: name, phone, email (opcional), address (opcional).
            
    Returns:
        dict: Datos del contacto creado.
    """
    driver.get(f"{base_url}/add_contact")
    
    driver.find_element(By.ID, "name").send_keys(contact_data.get("name", ""))
    driver.find_element(By.ID, "phone").send_keys(contact_data.get("phone", ""))
    
    if contact_data.get("email"):
        driver.find_element(By.ID, "email").send_keys(contact_data["email"])
    
    if contact_data.get("address"):
        driver.find_element(By.ID, "address").send_keys(contact_data["address"])
    
    driver.find_element(By.CSS_SELECTOR, "button[type='submit']").click()
    
    # Esperar a que se redirija
    wait_for_url_contains(driver, "/contacts")
    
    return contact_data

def clear_form_fields(driver, field_ids):
    """
    Limpia los campos de un formulario.
    
    Args:
        driver: Instancia del WebDriver.
        field_ids (list): Lista de IDs de campos a limpiar.
    """
    for field_id in field_ids:
        try:
            element = driver.find_element(By.ID, field_id)
            element.clear()
        except NoSuchElementException:
            continue

# ============================================================================
# FUNCIONES PARA CAPTURAS DE PANTALLA
# ============================================================================

def take_screenshot_with_timestamp(driver, test_name):
    """
    Toma una captura de pantalla con timestamp.
    
    Args:
        driver: Instancia del WebDriver.
        test_name (str): Nombre de la prueba.
        
    Returns:
        str: Ruta del archivo de captura.
    """
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"{test_name}_{timestamp}.png"
    
    # Crear directorio si no existe
    screenshots_dir = os.path.join("tests", "screenshots")
    os.makedirs(screenshots_dir, exist_ok=True)
    
    # Ruta completa
    screenshot_path = os.path.join(screenshots_dir, filename)
    
    driver.save_screenshot(screenshot_path)
    return screenshot_path

# ============================================================================
# FUNCIONES DE VALIDACIÓN
# ============================================================================

def validate_email_format(email):
    """
    Valida el formato de un email.
    
    Args:
        email (str): Email a validar.
        
    Returns:
        bool: True si el email tiene formato válido.
    """
    import re
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return re.match(pattern, email) is not None

def validate_phone_format(phone):
    """
    Valida el formato de un número de teléfono dominicano.
    
    Args:
        phone (str): Número de teléfono a validar.
        
    Returns:
        bool: True si el teléfono tiene formato válido.
    """
    import re
    pattern = r'^[0-9]{10}$'
    return re.match(pattern, phone) is not None

# ============================================================================
# FUNCIONES PARA MANEJO DE DATOS DE PRUEBA
# ============================================================================

def get_test_user_data():
    """
    Genera datos de prueba para un usuario.
    
    Returns:
        dict: Datos de usuario.
    """
    return {
        "username": generate_unique_username(),
        "email": generate_unique_email(),
        "password": "Test123!"
    }

def get_test_contact_data():
    """
    Genera datos de prueba para un contacto.
    
    Returns:
        dict: Datos de contacto.
    """
    return {
        "name": generate_unique_contact_name(),
        "phone": generate_phone_number(),
        "email": generate_unique_email("contacto"),
        "address": "Calle de Prueba #123, Santo Domingo"
    }

# ============================================================================
# FUNCIONES PARA LIMPIEZA
# ============================================================================

def clear_browser_data(driver):
    """
    Limpia cookies y almacenamiento del navegador.
    
    Args:
        driver: Instancia del WebDriver.
    """
    driver.delete_all_cookies()
    driver.execute_script("window.localStorage.clear();")
    driver.execute_script("window.sessionStorage.clear();")

# ============================================================================
# FUNCIONES PARA REPORTES
# ============================================================================

def log_test_step(step_description):
    """
    Registra un paso de prueba en la consola.
    
    Args:
        step_description (str): Descripción del paso.
    """
    timestamp = datetime.now().strftime("%H:%M:%S")
    print(f"[{timestamp}] {step_description}")

def create_test_summary(test_results):
    """
    Crea un resumen de resultados de pruebas.
    
    Args:
        test_results (list): Lista de resultados de pruebas.
        
    Returns:
        str: Resumen formateado.
    """
    total = len(test_results)
    passed = sum(1 for result in test_results if result["status"] == "PASS")
    failed = sum(1 for result in test_results if result["status"] == "FAIL")
    
    summary = f"""
    📊 RESUMEN DE PRUEBAS
    ====================
    Total de pruebas: {total}
    ✅ Aprobadas: {passed}
    ❌ Fallidas: {failed}
    📈 Porcentaje de éxito: {(passed/total*100):.1f}%
    """
    
    return summary