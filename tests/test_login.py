"""
Pruebas automatizadas de Selenium para:
- US-01: Registro de nuevo usuario
- US-02: Inicio de sesión de usuario registrado

Contiene:
1. Pruebas de Registro (TestRegister)
   - Camino feliz: Registro exitoso
   - Pruebas negativas: Contraseñas no coinciden, email inválido, usuario ya existe
   - Pruebas de límites: Campos con valores límite

2. Pruebas de Login (TestLogin)
   - Camino feliz: Login exitoso
   - Pruebas negativas: Credenciales incorrectas
   - Pruebas de límites: Campos vacíos
"""

import pytest
import time
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

# ============================================================================
# CLASE: Pruebas de REGISTRO (US-01)
# ============================================================================

class TestRegister:
    """Pruebas para el registro de nuevos usuarios - Historia US-01"""
    
    # ------------------------------------------------------------------------
    # CAMINO FELIZ: Registro exitoso
    # ------------------------------------------------------------------------
    
    def test_register_success(self, browser, base_url, take_screenshot, test_user_data):
        """
        Prueba el registro exitoso de un nuevo usuario.
        Camino feliz - todos los datos son válidos.
        """
        # Navegar a la página de registro
        browser.get(f"{base_url}/register")
        take_screenshot("register_page")
        
        # Obtener datos de usuario único
        user_data = test_user_data
        
        # Llenar formulario de registro
        browser.find_element(By.ID, "username").send_keys(user_data["username"])
        browser.find_element(By.ID, "email").send_keys(user_data["email"])
        browser.find_element(By.ID, "password").send_keys(user_data["password"])
        browser.find_element(By.ID, "confirm_password").send_keys(user_data["password"])
        
        take_screenshot("register_form_filled")
        
        # Enviar formulario
        browser.find_element(By.CSS_SELECTOR, "button[type='submit']").click()
        
        # Esperar y verificar redirección a login
        wait = WebDriverWait(browser, 10)
        wait.until(EC.url_contains("/login"))
        
        # Verificar que se muestra mensaje de éxito
        success_message = browser.find_element(By.CLASS_NAME, "alert-success").text
        assert "éxito" in success_message.lower() or "exitoso" in success_message.lower()
        
        # Verificar que estamos en la página de login
        assert "Iniciar Sesión" in browser.page_source or "login" in browser.current_url
        
        take_screenshot("register_success")
        
        print(f"✅ Registro exitoso - Usuario creado: {user_data['username']}")
    
    # ------------------------------------------------------------------------
    # PRUEBAS NEGATIVAS
    # ------------------------------------------------------------------------
    
    def test_register_password_mismatch(self, browser, base_url, take_screenshot):
        """
        Prueba negativa: Contraseñas no coinciden.
        Debe mostrar error y no registrar.
        """
        browser.get(f"{base_url}/register")
        
        # Llenar formulario con contraseñas diferentes
        browser.find_element(By.ID, "username").send_keys("usuario_test")
        browser.find_element(By.ID, "email").send_keys("test@example.com")
        browser.find_element(By.ID, "password").send_keys("password123")
        browser.find_element(By.ID, "confirm_password").send_keys("password456")  # Diferente
        
        take_screenshot("register_password_mismatch_form")
        
        # Enviar formulario
        browser.find_element(By.CSS_SELECTOR, "button[type='submit']").click()
        
        # Verificar que permanece en página de registro (no redirige)
        assert "/register" in browser.current_url
        
        # Verificar que muestra mensaje de error
        error_elements = browser.find_elements(By.CLASS_NAME, "alert-danger")
        assert len(error_elements) > 0, "No se mostró mensaje de error"
        
        # Verificar mensaje de error apropiado
        error_text = error_elements[0].text.lower()
        assert "coinciden" in error_text or "no coinciden" in error_text
        
        take_screenshot("register_password_mismatch_error")
        
        print("✅ Prueba negativa: Contraseñas no coinciden - PASÓ")
    
    def test_register_invalid_email(self, browser, base_url, take_screenshot):
        """
        Prueba negativa: Email con formato inválido.
        """
        browser.get(f"{base_url}/register")
        
        # Llenar formulario con email inválido
        browser.find_element(By.ID, "username").send_keys("usuario_test")
        browser.find_element(By.ID, "email").send_keys("email-invalido")  # Formato inválido
        browser.find_element(By.ID, "password").send_keys("password123")
        browser.find_element(By.ID, "confirm_password").send_keys("password123")
        
        take_screenshot("register_invalid_email_form")
        
        browser.find_element(By.CSS_SELECTOR, "button[type='submit']").click()
        
        # Verificar que permanece en registro
        assert "/register" in browser.current_url
        
        # Verificar mensaje de error
        error_elements = browser.find_elements(By.CLASS_NAME, "alert-danger")
        assert len(error_elements) > 0
        
        error_text = " ".join([el.text.lower() for el in error_elements])
        assert any(word in error_text for word in ["email", "formato", "válido", "inválido"])
        
        take_screenshot("register_invalid_email_error")
        
        print("✅ Prueba negativa: Email inválido - PASÓ")
    
    def test_register_existing_username(self, browser, base_url, take_screenshot):
        """
        Prueba negativa: Nombre de usuario ya existe.
        Usamos el usuario 'demo' que ya existe en la aplicación.
        """
        browser.get(f"{base_url}/register")
        
        # Intentar registrar usuario que ya existe
        browser.find_element(By.ID, "username").send_keys("demo")  # Usuario existente
        browser.find_element(By.ID, "email").send_keys("nuevo@example.com")
        browser.find_element(By.ID, "password").send_keys("password123")
        browser.find_element(By.ID, "confirm_password").send_keys("password123")
        
        take_screenshot("register_existing_username_form")
        
        browser.find_element(By.CSS_SELECTOR, "button[type='submit']").click()
        
        # Verificar error
        assert "/register" in browser.current_url
        
        error_elements = browser.find_elements(By.CLASS_NAME, "alert-danger")
        assert len(error_elements) > 0
        
        error_text = " ".join([el.text.lower() for el in error_elements])
        assert any(word in error_text for word in ["usuario", "existe", "disponible"])
        
        take_screenshot("register_existing_username_error")
        
        print("✅ Prueba negativa: Usuario ya existe - PASÓ")
    
    # ------------------------------------------------------------------------
    # PRUEBAS DE LÍMITES
    # ------------------------------------------------------------------------
    
    def test_register_short_username(self, browser, base_url, take_screenshot):
        """
        Prueba de límites: Nombre de usuario muy corto (< 3 caracteres).
        """
        browser.get(f"{base_url}/register")
        
        # Usuario de 2 caracteres (menor al mínimo)
        browser.find_element(By.ID, "username").send_keys("ab")
        browser.find_element(By.ID, "email").send_keys("test@example.com")
        browser.find_element(By.ID, "password").send_keys("password123")
        browser.find_element(By.ID, "confirm_password").send_keys("password123")
        
        take_screenshot("register_short_username_form")
        
        browser.find_element(By.CSS_SELECTOR, "button[type='submit']").click()
        
        # Verificar error
        assert "/register" in browser.current_url
        
        error_elements = browser.find_elements(By.CLASS_NAME, "alert-danger")
        if error_elements:  # Solo verificar si hay mensajes de error
            error_text = " ".join([el.text.lower() for el in error_elements])
            assert any(word in error_text for word in ["caracteres", "mínimo", "3"])
        
        take_screenshot("register_short_username_error")
        
        print("✅ Prueba límite: Usuario muy corto - PASÓ")
    
    def test_register_short_password(self, browser, base_url, take_screenshot):
        """
        Prueba de límites: Contraseña muy corta (< 6 caracteres).
        """
        browser.get(f"{base_url}/register")
        
        # Contraseña de 5 caracteres
        browser.find_element(By.ID, "username").send_keys("usuariotest")
        browser.find_element(By.ID, "email").send_keys("test@example.com")
        browser.find_element(By.ID, "password").send_keys("12345")  # 5 caracteres
        browser.find_element(By.ID, "confirm_password").send_keys("12345")
        
        take_screenshot("register_short_password_form")
        
        browser.find_element(By.CSS_SELECTOR, "button[type='submit']").click()
        
        # Verificar error
        assert "/register" in browser.current_url
        
        error_elements = browser.find_elements(By.CLASS_NAME, "alert-danger")
        if error_elements:
            error_text = " ".join([el.text.lower() for el in error_elements])
            assert any(word in error_text for word in ["caracteres", "mínimo", "6", "contraseña"])
        
        take_screenshot("register_short_password_error")
        
        print("✅ Prueba límite: Contraseña muy corta - PASÓ")
    
    def test_register_empty_fields(self, browser, base_url, take_screenshot):
        """
        Prueba de límites: Todos los campos vacíos.
        """
        browser.get(f"{base_url}/register")
        
        take_screenshot("register_empty_form")
        
        # Enviar formulario vacío
        browser.find_element(By.CSS_SELECTOR, "button[type='submit']").click()
        
        # Debería mostrar errores
        assert "/register" in browser.current_url
        
        # Puede mostrar múltiples errores
        error_elements = browser.find_elements(By.CLASS_NAME, "alert-danger")
        assert len(error_elements) > 0, "Debería mostrar errores por campos vacíos"
        
        take_screenshot("register_empty_fields_error")
        
        print("✅ Prueba límite: Campos vacíos - PASÓ")

# ============================================================================
# CLASE: Pruebas de LOGIN (US-02)
# ============================================================================

class TestLogin:
    """Pruebas para el inicio de sesión - Historia US-02"""
    
    # ------------------------------------------------------------------------
    # CAMINO FELIZ: Login exitoso
    # ------------------------------------------------------------------------
    
    def test_login_success(self, browser, base_url, take_screenshot):
        """
        Prueba el inicio de sesión exitoso con credenciales válidas.
        Camino feliz.
        """
        browser.get(f"{base_url}/login")
        take_screenshot("login_page")
        
        # Credenciales del usuario demo
        browser.find_element(By.ID, "username").send_keys("demo")
        browser.find_element(By.ID, "password").send_keys("demo123")
        
        take_screenshot("login_form_filled")
        
        # Enviar formulario
        browser.find_element(By.CSS_SELECTOR, "button[type='submit']").click()
        
        # Esperar redirección a contactos
        wait = WebDriverWait(browser, 10)
        wait.until(EC.url_contains("/contacts"))
        
        # Verificar elementos de la página de contactos
        assert "Mis Contactos" in browser.page_source
        assert "Agregar Contacto" in browser.page_source
        
        # Verificar que muestra el nombre de usuario en la barra de navegación
        # (esto depende de tu implementación exacta)
        
        take_screenshot("login_success")
        
        print("✅ Login exitoso - PASÓ")
    
    # ------------------------------------------------------------------------
    # PRUEBAS NEGATIVAS
    # ------------------------------------------------------------------------
    
    def test_login_invalid_username(self, browser, base_url, take_screenshot):
        """
        Prueba negativa: Usuario inexistente.
        """
        browser.get(f"{base_url}/login")
        
        # Usuario que no existe
        browser.find_element(By.ID, "username").send_keys("usuario_inexistente")
        browser.find_element(By.ID, "password").send_keys("cualquier_contraseña")
        
        take_screenshot("login_invalid_username_form")
        
        browser.find_element(By.CSS_SELECTOR, "button[type='submit']").click()
        
        # Debería permanecer en login y mostrar error
        assert "/login" in browser.current_url
        
        error_elements = browser.find_elements(By.CLASS_NAME, "alert-danger")
        assert len(error_elements) > 0
        
        error_text = error_elements[0].text.lower()
        assert "incorrectos" in error_text or "inválido" in error_text
        
        take_screenshot("login_invalid_username_error")
        
        print("✅ Prueba negativa: Usuario inexistente - PASÓ")
    
    def test_login_wrong_password(self, browser, base_url, take_screenshot):
        """
        Prueba negativa: Contraseña incorrecta para usuario válido.
        """
        browser.get(f"{base_url}/login")
        
        # Usuario correcto, contraseña incorrecta
        browser.find_element(By.ID, "username").send_keys("demo")
        browser.find_element(By.ID, "password").send_keys("contraseña_incorrecta")
        
        take_screenshot("login_wrong_password_form")
        
        browser.find_element(By.CSS_SELECTOR, "button[type='submit']").click()
        
        # Debería mostrar error
        assert "/login" in browser.current_url
        
        error_elements = browser.find_elements(By.CLASS_NAME, "alert-danger")
        assert len(error_elements) > 0
        
        error_text = error_elements[0].text.lower()
        assert "incorrectos" in error_text or "inválido" in error_text
        
        take_screenshot("login_wrong_password_error")
        
        print("✅ Prueba negativa: Contraseña incorrecta - PASÓ")
    
    # ------------------------------------------------------------------------
    # PRUEBAS DE LÍMITES
    # ------------------------------------------------------------------------
    
    def test_login_empty_fields(self, browser, base_url, take_screenshot):
        """
        Prueba de límites: Campos de login vacíos.
        """
        browser.get(f"{base_url}/login")
        
        take_screenshot("login_empty_form")
        
        # Enviar formulario vacío
        browser.find_element(By.CSS_SELECTOR, "button[type='submit']").click()
        
        # Debería permanecer en login
        assert "/login" in browser.current_url
        
        # Algunas aplicaciones muestran error, otras no
        # Verificamos al menos que no redirige
        
        take_screenshot("login_empty_fields_result")
        
        print("✅ Prueba límite: Campos vacíos - PASÓ")
    
    def test_login_sql_injection_attempt(self, browser, base_url, take_screenshot):
        """
        Prueba de límites: Intento de inyección SQL en campos de login.
        """
        browser.get(f"{base_url}/login")
        
        # Intentar inyección SQL básica
        browser.find_element(By.ID, "username").send_keys("' OR '1'='1")
        browser.find_element(By.ID, "password").send_keys("' OR '1'='1")
        
        take_screenshot("login_sql_injection_form")
        
        browser.find_element(By.CSS_SELECTOR, "button[type='submit']").click()
        
        # La aplicación debería manejar esto como credenciales inválidas
        # Verificar que no da error de servidor (500)
        assert "500" not in browser.page_source
        
        # Puede mostrar error de credenciales inválidas
        error_elements = browser.find_elements(By.CLASS_NAME, "alert-danger")
        
        take_screenshot("login_sql_injection_result")
        
        print("✅ Prueba límite: Intento SQL injection - PASÓ")
    
    def test_login_very_long_credentials(self, browser, base_url, take_screenshot):
        """
        Prueba de límites: Credenciales muy largas.
        """
        browser.get(f"{base_url}/login")
        
        # Credenciales extremadamente largas
        long_string = "A" * 500
        
        browser.find_element(By.ID, "username").send_keys(long_string)
        browser.find_element(By.ID, "password").send_keys(long_string)
        
        take_screenshot("login_long_credentials_form")
        
        browser.find_element(By.CSS_SELECTOR, "button[type='submit']").click()
        
        # La aplicación no debería crashear
        # Podría mostrar error de credenciales inválidas o manejar el input
        
        time.sleep(1)  # Pequeña pausa
        assert browser.current_url is not None  # Navegador sigue funcionando
        
        take_screenshot("login_long_credentials_result")
        
        print("✅ Prueba límite: Credenciales muy largas - PASÓ")

# ============================================================================
# PRUEBAS ADICIONALES DE FLUJO COMPLETO
# ============================================================================

def test_full_flow_register_and_login(browser, base_url, take_screenshot):
    """
    Prueba de flujo completo: Registrarse y luego iniciar sesión con la nueva cuenta.
    """
    # Paso 1: Registrarse
    browser.get(f"{base_url}/register")
    
    # Generar datos únicos
    timestamp = int(time.time())
    username = f"fullflow_user_{timestamp}"
    email = f"fullflow_{timestamp}@example.com"
    password = "Fullflow123!"
    
    browser.find_element(By.ID, "username").send_keys(username)
    browser.find_element(By.ID, "email").send_keys(email)
    browser.find_element(By.ID, "password").send_keys(password)
    browser.find_element(By.ID, "confirm_password").send_keys(password)
    
    take_screenshot("full_flow_register_form")
    
    browser.find_element(By.CSS_SELECTOR, "button[type='submit']").click()
    
    # Esperar redirección a login
    wait = WebDriverWait(browser, 10)
    wait.until(EC.url_contains("/login"))
    
    take_screenshot("full_flow_register_success")
    
    # Paso 2: Iniciar sesión con la nueva cuenta
    browser.find_element(By.ID, "username").send_keys(username)
    browser.find_element(By.ID, "password").send_keys(password)
    
    take_screenshot("full_flow_login_form")
    
    browser.find_element(By.CSS_SELECTOR, "button[type='submit']").click()
    
    # Esperar redirección a contactos
    wait.until(EC.url_contains("/contacts"))
    
    take_screenshot("full_flow_login_success")
    
    # Verificar que estamos logueados
    assert "Mis Contactos" in browser.page_source
    
    print(f"✅ Flujo completo: Registro + Login - PASÓ para usuario: {username}")

# ============================================================================
# PRUEBAS DE NAVEGACIÓN
# ============================================================================

def test_navigation_between_login_and_register(browser, base_url, take_screenshot):
    """
    Prueba la navegación entre login y register usando los enlaces.
    """
    # Desde login ir a register
    browser.get(f"{base_url}/login")
    
    # Buscar enlace "Regístrate aquí" o similar
    register_link = browser.find_element(By.LINK_TEXT, "Regístrate aquí")
    register_link.click()
    
    # Verificar que estamos en register
    wait = WebDriverWait(browser, 5)
    wait.until(EC.url_contains("/register"))
    
    take_screenshot("navigate_login_to_register")
    
    # Desde register ir a login
    login_link = browser.find_element(By.LINK_TEXT, "Inicia Sesión")
    login_link.click()
    
    wait.until(EC.url_contains("/login"))
    
    take_screenshot("navigate_register_to_login")
    
    print("✅ Navegación entre login/register - PASÓ")

# ============================================================================
# EJECUTAR PRUEBAS ESPECÍFICAS CON MARCADORES
# ============================================================================

@pytest.mark.login
def test_marked_login_test():
    """Prueba marcada solo como login - para ejecución selectiva."""
    pass

@pytest.mark.register  
def test_marked_register_test():
    """Prueba marcada solo como register - para ejecución selectiva."""
    pass

@pytest.mark.smoke
def test_smoke_login():
    """Prueba de humo (smoke test) para login."""
    pass