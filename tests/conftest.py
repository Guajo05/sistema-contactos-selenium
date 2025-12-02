"""
Configuración global de pytest para pruebas Selenium.
Este archivo se ejecuta automáticamente antes de cualquier prueba.
"""

import pytest
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
import os
import sys
import time
from datetime import datetime
import logging

# Configurar logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Añadir el directorio raíz al path para importar la app Flask
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

# ============================================================================
# FIXTURE PRINCIPAL: Navegador Chrome
# ============================================================================

@pytest.fixture(scope="session")
def browser():
    """
    Fixture para inicializar y cerrar el navegador.
    Se ejecuta una vez por sesión de pruebas.
    """
    logger.info("🚀 Inicializando navegador Chrome...")
    
    # Configurar opciones de Chrome
    chrome_options = Options()
    
    # OPCIÓN: Modo visible (comenta las siguientes 2 líneas para modo headless)
    chrome_options.add_argument("--start-maximized")
    # chrome_options.add_argument("--headless")  # <-- Descomenta para no ver el navegador
    # chrome_options.add_argument("--disable-gpu")  # <-- Descomenta para headless
    
    chrome_options.add_argument("--no-sandbox")
    chrome_options.add_argument("--disable-dev-shm-usage")
    chrome_options.add_argument("--window-size=1920,1080")
    chrome_options.add_argument("--disable-notifications")
    chrome_options.add_argument("--lang=es")
    
    # Evitar mensajes de automatización
    chrome_options.add_experimental_option("excludeSwitches", ["enable-automation"])
    chrome_options.add_experimental_option('useAutomationExtension', False)
    
    try:
        # Usar ChromeDriverManager para manejar automáticamente el driver
        from webdriver_manager.chrome import ChromeDriverManager
        service = Service(ChromeDriverManager().install())
        logger.info("✅ ChromeDriver instalado automáticamente")
    except Exception as e:
        logger.warning(f"⚠️  ChromeDriverManager falló: {e}")
        # Fallback a ChromeDriver local
        service = Service()
    
    # Inicializar Chrome
    driver = webdriver.Chrome(service=service, options=chrome_options)
    
    # Configurar timeouts
    driver.implicitly_wait(10)  # Espera implícita de 10 segundos
    driver.set_page_load_timeout(30)  # Timeout para carga de página
    driver.set_script_timeout(10)  # Timeout para scripts JavaScript
    
    logger.info("✅ Navegador inicializado correctamente")
    
    # Entregar el driver a las pruebas
    yield driver
    
    # Cerrar el navegador después de todas las pruebas
    logger.info("🛑 Cerrando navegador...")
    driver.quit()

# ============================================================================
# FIXTURE: URL base de la aplicación
# ============================================================================

@pytest.fixture(scope="session")
def base_url():
    """URL base donde corre la aplicación Flask."""
    return "http://localhost:5000"

# ============================================================================
# FIXTURE: Tomar capturas de pantalla automáticas
# ============================================================================

@pytest.fixture(scope="function")
def take_screenshot(browser, request):
    """
    Fixture para tomar capturas de pantalla automáticas.
    Se ejecuta en cada función de prueba.
    """
    def _take_screenshot(name=None):
        if name is None:
            # Usar el nombre de la prueba como nombre del screenshot
            name = request.node.name
            # Limpiar caracteres no válidos para nombres de archivo
            name = "".join(c for c in name if c.isalnum() or c in ('_', '-')).rstrip()
        
        # Crear timestamp único
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"screenshots/{name}_{timestamp}.png"
        
        # Crear directorio si no existe
        screenshots_dir = os.path.join("tests", "screenshots")
        os.makedirs(screenshots_dir, exist_ok=True)
        
        # Ruta completa del archivo
        screenshot_path = os.path.join("tests", filename)
        
        # Tomar captura de pantalla
        browser.save_screenshot(screenshot_path)
        logger.info(f"📸 Captura guardada: {filename}")
        
        return screenshot_path
    
    return _take_screenshot

# ============================================================================
# FIXTURE: Login de usuario de prueba
# ============================================================================

@pytest.fixture
def login_user(browser, base_url, take_screenshot):
    """
    Fixture para iniciar sesión con credenciales de prueba.
    Retorna el navegador ya autenticado.
    """
    def _login_user(username="demo", password="demo123"):
        # Navegar a la página de login
        browser.get(f"{base_url}/login")
        take_screenshot("pagina_login")
        time.sleep(1)  # Pequeña pausa para cargar
        
        # Rellenar formulario
        username_field = browser.find_element(By.ID, "username")
        password_field = browser.find_element(By.ID, "password")
        submit_button = browser.find_element(By.CSS_SELECTOR, "button[type='submit']")
        
        username_field.clear()
        username_field.send_keys(username)
        password_field.clear()
        password_field.send_keys(password)
        
        take_screenshot("formulario_login_llenado")
        
        # Hacer clic en el botón de login
        submit_button.click()
        
        # Esperar a que se complete el login
        time.sleep(2)
        take_screenshot("despues_login")
        
        # Verificar que el login fue exitoso
        wait = WebDriverWait(browser, 10)
        try:
            wait.until(EC.url_contains("/contacts"))
            logger.info(f"✅ Login exitoso para usuario: {username}")
        except:
            logger.warning("⚠️  Posible fallo en login")
        
        return browser
    
    return _login_user

# ============================================================================
# FIXTURE: Navegador ya autenticado
# ============================================================================

@pytest.fixture
def logged_in_browser(browser, base_url, take_screenshot):
    """
    Fixture que retorna un navegador ya autenticado.
    Útil para pruebas que requieren sesión activa.
    """
    # Navegar a login
    browser.get(f"{base_url}/login")
    
    # Credenciales por defecto
    browser.find_element(By.ID, "username").send_keys("demo")
    browser.find_element(By.ID, "password").send_keys("demo123")
    browser.find_element(By.CSS_SELECTOR, "button[type='submit']").click()
    
    # Esperar redirección
    wait = WebDriverWait(browser, 10)
    wait.until(EC.url_contains("/contacts"))
    
    take_screenshot("sesion_iniciada")
    
    return browser

# ============================================================================
# FIXTURE: Datos de prueba
# ============================================================================

@pytest.fixture
def test_user_data():
    """Genera datos de usuario únicos para pruebas."""
    timestamp = int(time.time())
    return {
        "username": f"testuser_{timestamp}",
        "email": f"test_{timestamp}@example.com",
        "password": "Test123!"
    }

@pytest.fixture
def test_contact_data():
    """Datos de ejemplo para contactos."""
    return {
        "name": "Juan Pérez",
        "phone": "8091234567",
        "email": "juan.perez@example.com",
        "address": "Calle Principal #123, Santo Domingo"
    }

# ============================================================================
# HOOKS para reportes HTML y capturas en fallos
# ============================================================================

@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item, call):
    """
    Hook para capturar screenshots automáticamente cuando falla una prueba
    y agregarlos al reporte HTML.
    """
    outcome = yield
    report = outcome.get_result()
    
    # Solo tomar screenshot si la prueba falló
    if report.when == "call" and report.failed:
        # Obtener el navegador si está disponible
        browser = item.funcargs.get('browser', None)
        if browser:
            try:
                # Crear directorio de screenshots
                screenshots_dir = os.path.join("tests", "screenshots")
                os.makedirs(screenshots_dir, exist_ok=True)
                
                # Generar nombre único
                timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                test_name = item.name.replace("[", "_").replace("]", "_").replace("/", "_")
                screenshot_name = f"FAILED_{test_name}_{timestamp}.png"
                screenshot_path = os.path.join(screenshots_dir, screenshot_name)
                
                # Tomar screenshot
                browser.save_screenshot(screenshot_path)
                logger.info(f"📸 Screenshot por fallo: {screenshot_name}")
                
                # Agregar al reporte HTML
                if hasattr(item.config, 'pluginmanager'):
                    html_plugin = item.config.pluginmanager.getplugin('html')
                    if html_plugin:
                        # Leer imagen como base64
                        with open(screenshot_path, "rb") as f:
                            img_data = f.read()
                        
                        # Agregar al reporte
                        extra = getattr(report, 'extra', [])
                        extra.append(html_plugin.extras.png(img_data))
                        report.extra = extra
                        
            except Exception as e:
                logger.error(f"❌ Error al tomar screenshot: {e}")

def pytest_html_report_title(report):
    """Establece el título del reporte HTML."""
    report.title = "Reporte de Pruebas - Sistema de Contactos"

def pytest_configure(config):
    """
    Configuración inicial de pytest.
    Se ejecuta al inicio de la ejecución de pruebas.
    """
    # Crear directorios necesarios
    os.makedirs("tests/report", exist_ok=True)
    os.makedirs("tests/screenshots", exist_ok=True)
    
    # Configurar metadatos del reporte
    if hasattr(config, '_metadata'):
        config._metadata['Proyecto'] = 'Sistema de Contactos'
        config._metadata['Pruebas'] = 'Selenium + Python'
        config._metadata['Aplicación'] = 'http://localhost:5000'
        config._metadata['Navegador'] = 'Chrome'
        config._metadata['Fecha'] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

# ============================================================================
# FIXTURE: Esperas explícitas
# ============================================================================

@pytest.fixture
def wait(browser):
    """Fixture para esperas explícitas."""
    return WebDriverWait(browser, 10)

# ============================================================================
# FIXTURE: Limpiar cookies
# ============================================================================

@pytest.fixture(autouse=True)
def clean_cookies(browser):
    """
    Fixture que se ejecuta automáticamente después de cada prueba
    para limpiar cookies y almacenamiento local.
    """
    yield
    # Limpiar después de cada test
    browser.delete_all_cookies()
    browser.execute_script("window.localStorage.clear();")
    browser.execute_script("window.sessionStorage.clear();")

# ============================================================================
# CONFIGURACIÓN DE MARCADORES
# ============================================================================

def pytest_configure(config):
    """Registrar marcadores personalizados para organizar pruebas."""
    config.addinivalue_line(
        "markers",
        "login: pruebas relacionadas con inicio de sesión"
    )
    config.addinivalue_line(
        "markers",
        "register: pruebas relacionadas con registro de usuarios"
    )
    config.addinivalue_line(
        "markers",
        "crud: pruebas de operaciones CRUD de contactos"
    )
    config.addinivalue_line(
        "markers",
        "smoke: pruebas de humo (básicas y críticas)"
    )
    config.addinivalue_line(
        "markers",
        "regression: pruebas de regresión"
    )
    config.addinivalue_line(
        "markers",
        "negative: pruebas de casos negativos"
    )
    config.addinivalue_line(
        "markers",
        "boundary: pruebas de límites"
    )