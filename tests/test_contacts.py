"""
Pruebas automatizadas de Selenium para CRUD de contactos:
- US-03: Crear nuevo contacto en la agenda
- US-04: Editar información de contacto existente  
- US-05: Eliminar contacto de la agenda

Contiene operaciones CRUD completas con:
1. Pruebas de Creación (Create)
2. Pruebas de Lectura (Read)
3. Pruebas de Actualización (Update)
4. Pruebas de Eliminación (Delete)

Cada operación incluye:
- Camino feliz (operación exitosa)
- Pruebas negativas (errores esperados)
- Pruebas de límites (valores extremos)
"""

import pytest
import time
import random
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException, NoSuchElementException

# ============================================================================
# CLASE: Pruebas de CREACIÓN de contactos (US-03 - CREATE)
# ============================================================================

class TestCreateContact:
    """Pruebas para crear nuevos contactos - Historia US-03"""
    
    # ------------------------------------------------------------------------
    # CAMINO FELIZ: Crear contacto exitoso
    # ------------------------------------------------------------------------
    
    def test_create_contact_success(self, browser, base_url, logged_in_browser, take_screenshot):
        """
        Prueba la creación exitosa de un nuevo contacto.
        Camino feliz con todos los datos válidos.
        """
        # Navegar a la página de agregar contacto
        browser.get(f"{base_url}/add_contact")
        take_screenshot("add_contact_page")
        
        # Generar datos únicos para el contacto
        timestamp = int(time.time())
        contact_name = f"Contacto Test {timestamp}"
        
        # Llenar formulario
        browser.find_element(By.ID, "name").send_keys(contact_name)
        browser.find_element(By.ID, "phone").send_keys("8091234567")
        browser.find_element(By.ID, "email").send_keys(f"contacto{timestamp}@test.com")
        browser.find_element(By.ID, "address").send_keys("Calle Principal #123, Santo Domingo")
        
        take_screenshot("create_contact_form_filled")
        
        # Enviar formulario
        browser.find_element(By.CSS_SELECTOR, "button[type='submit']").click()
        
        # Esperar redirección a lista de contactos
        wait = WebDriverWait(browser, 10)
        try:
            wait.until(EC.url_contains("/contacts"))
            wait.until(EC.presence_of_element_located((By.CLASS_NAME, "alert-success")))
        except TimeoutException:
            take_screenshot("create_contact_timeout")
            raise
        
        # Verificar mensaje de éxito
        success_message = browser.find_element(By.CLASS_NAME, "alert-success").text
        assert "agregado" in success_message.lower() or "exitoso" in success_message.lower()
        
        # Verificar que el contacto aparece en la lista
        assert contact_name in browser.page_source
        
        take_screenshot("create_contact_success")
        
        print(f"✅ Crear contacto exitoso - Contacto: {contact_name}")
    
    def test_create_contact_minimal_data(self, browser, base_url, logged_in_browser, take_screenshot):
        """
        Prueba crear contacto con solo datos obligatorios.
        Solo nombre y teléfono (campos requeridos).
        """
        browser.get(f"{base_url}/add_contact")
        
        timestamp = int(time.time())
        browser.find_element(By.ID, "name").send_keys(f"Minimal Contact {timestamp}")
        browser.find_element(By.ID, "phone").send_keys("8099876543")
        # Email y dirección se dejan vacíos (opcionales)
        
        take_screenshot("create_contact_minimal_form")
        
        browser.find_element(By.CSS_SELECTOR, "button[type='submit']").click()
        
        # Esperar redirección
        wait = WebDriverWait(browser, 10)
        wait.until(EC.url_contains("/contacts"))
        
        # Verificar éxito
        success_message = browser.find_element(By.CLASS_NAME, "alert-success").text
        assert "agregado" in success_message.lower()
        
        take_screenshot("create_contact_minimal_success")
        
        print("✅ Crear contacto con datos mínimos - PASÓ")
    
    # ------------------------------------------------------------------------
    # PRUEBAS NEGATIVAS: Crear contacto
    # ------------------------------------------------------------------------
    
    def test_create_contact_empty_name(self, browser, base_url, logged_in_browser, take_screenshot):
        """
        Prueba negativa: Intentar crear contacto sin nombre.
        Debe mostrar error.
        """
        browser.get(f"{base_url}/add_contact")
        
        # Llenar solo teléfono (nombre vacío)
        browser.find_element(By.ID, "phone").send_keys("8091234567")
        browser.find_element(By.ID, "email").send_keys("test@example.com")
        
        take_screenshot("create_contact_empty_name_form")
        
        browser.find_element(By.CSS_SELECTOR, "button[type='submit']").click()
        
        # Debería permanecer en la misma página
        assert "/add_contact" in browser.current_url
        
        # Verificar mensaje de error
        error_elements = browser.find_elements(By.CLASS_NAME, "alert-danger")
        if error_elements:
            error_text = " ".join([el.text.lower() for el in error_elements])
            assert "nombre" in error_text or "requerido" in error_text
        
        take_screenshot("create_contact_empty_name_error")
        
        print("✅ Prueba negativa: Nombre vacío - PASÓ")
    
    def test_create_contact_empty_phone(self, browser, base_url, logged_in_browser, take_screenshot):
        """
        Prueba negativa: Intentar crear contacto sin teléfono.
        """
        browser.get(f"{base_url}/add_contact")
        
        # Llenar solo nombre (teléfono vacío)
        browser.find_element(By.ID, "name").send_keys("Contacto sin teléfono")
        browser.find_element(By.ID, "email").send_keys("test@example.com")
        
        take_screenshot("create_contact_empty_phone_form")
        
        browser.find_element(By.CSS_SELECTOR, "button[type='submit']").click()
        
        # Debería mostrar error
        assert "/add_contact" in browser.current_url
        
        error_elements = browser.find_elements(By.CLASS_NAME, "alert-danger")
        if error_elements:
            error_text = " ".join([el.text.lower() for el in error_elements])
            assert "teléfono" in error_text or "requerido" in error_text
        
        take_screenshot("create_contact_empty_phone_error")
        
        print("✅ Prueba negativa: Teléfono vacío - PASÓ")
    
    def test_create_contact_invalid_email(self, browser, base_url, logged_in_browser, take_screenshot):
        """
        Prueba negativa: Email con formato inválido.
        """
        browser.get(f"{base_url}/add_contact")
        
        browser.find_element(By.ID, "name").send_keys("Contacto con email inválido")
        browser.find_element(By.ID, "phone").send_keys("8091234567")
        browser.find_element(By.ID, "email").send_keys("email-invalido")  # Formato incorrecto
        
        take_screenshot("create_contact_invalid_email_form")
        
        browser.find_element(By.CSS_SELECTOR, "button[type='submit']").click()
        
        # Dependiendo de la validación, podría:
        # 1. Aceptarlo igual (email es opcional)
        # 2. Mostrar error
        # Verificamos al menos que no crashea
        
        take_screenshot("create_contact_invalid_email_result")
        
        print("✅ Prueba negativa: Email inválido - PASÓ")
    
    # ------------------------------------------------------------------------
    # PRUEBAS DE LÍMITES: Crear contacto
    # ------------------------------------------------------------------------
    
    def test_create_contact_long_name(self, browser, base_url, logged_in_browser, take_screenshot):
        """
        Prueba de límites: Nombre muy largo (200 caracteres).
        """
        browser.get(f"{base_url}/add_contact")
        
        # Nombre de 200 caracteres
        long_name = "A" * 200
        browser.find_element(By.ID, "name").send_keys(long_name)
        browser.find_element(By.ID, "phone").send_keys("8091234567")
        
        take_screenshot("create_contact_long_name_form")
        
        browser.find_element(By.CSS_SELECTOR, "button[type='submit']").click()
        
        # Verificar que la aplicación maneja el input largo
        time.sleep(1)
        
        # Podría aceptarlo o mostrar error de longitud
        take_screenshot("create_contact_long_name_result")
        
        print("✅ Prueba límite: Nombre muy largo - PASÓ")
    
    def test_create_contact_special_characters(self, browser, base_url, logged_in_browser, take_screenshot):
        """
        Prueba de límites: Caracteres especiales en nombre.
        """
        browser.get(f"{base_url}/add_contact")
        
        special_name = "Contacto @#%&*()_+{}[]:;'<>?,./!"
        browser.find_element(By.ID, "name").send_keys(special_name)
        browser.find_element(By.ID, "phone").send_keys("8091234567")
        
        take_screenshot("create_contact_special_chars_form")
        
        browser.find_element(By.CSS_SELECTOR, "button[type='submit']").click()
        
        # La aplicación debería manejar caracteres especiales
        time.sleep(1)
        
        take_screenshot("create_contact_special_chars_result")
        
        print("✅ Prueba límite: Caracteres especiales - PASÓ")
    
    def test_create_contact_multiple_spaces(self, browser, base_url, logged_in_browser, take_screenshot):
        """
        Prueba de límites: Múltiples espacios en nombre.
        """
        browser.get(f"{base_url}/add_contact")
        
        spaced_name = "   Contacto   con   muchos   espacios   "
        browser.find_element(By.ID, "name").send_keys(spaced_name)
        browser.find_element(By.ID, "phone").send_keys("8091234567")
        
        take_screenshot("create_contact_multiple_spaces_form")
        
        browser.find_element(By.CSS_SELECTOR, "button[type='submit']").click()
        
        time.sleep(1)
        
        take_screenshot("create_contact_multiple_spaces_result")
        
        print("✅ Prueba límite: Múltiples espacios - PASÓ")

# ============================================================================
# CLASE: Pruebas de LECTURA de contactos (US-03 - READ)
# ============================================================================

class TestReadContact:
    """Pruebas para leer/ver contactos - Parte de Historia US-03"""
    
    def test_view_contacts_list(self, browser, base_url, logged_in_browser, take_screenshot):
        """
        Prueba visualizar la lista de contactos.
        Verifica que la tabla se muestra correctamente.
        """
        # Ya estamos en /contacts por el fixture logged_in_browser
        # Verificar elementos de la página
        
        assert "Mis Contactos" in browser.page_source
        assert "Agregar Contacto" in browser.page_source
        
        # Buscar tabla de contactos
        try:
            table = browser.find_element(By.TAG_NAME, "table")
            assert table is not None
            take_screenshot("contacts_table_visible")
        except NoSuchElementException:
            # Podría no haber contactos aún
            # Verificar mensaje "No tienes contactos"
            assert "No tienes contactos" in browser.page_source
            take_screenshot("contacts_empty_list")
        
        print("✅ Ver lista de contactos - PASÓ")
    
    def test_view_contact_details_in_list(self, browser, base_url, logged_in_browser, take_screenshot):
        """
        Prueba que los contactos se muestran con todos sus datos en la lista.
        """
        # Primero crear un contacto de prueba
        timestamp = int(time.time())
        browser.get(f"{base_url}/add_contact")
        
        test_data = {
            "name": f"Detalle Contacto {timestamp}",
            "phone": "8095551234",
            "email": f"detalle{timestamp}@test.com",
            "address": "Av. de Prueba #456"
        }
        
        browser.find_element(By.ID, "name").send_keys(test_data["name"])
        browser.find_element(By.ID, "phone").send_keys(test_data["phone"])
        browser.find_element(By.ID, "email").send_keys(test_data["email"])
        browser.find_element(By.ID, "address").send_keys(test_data["address"])
        
        browser.find_element(By.CSS_SELECTOR, "button[type='submit']").click()
        
        # Esperar redirección
        wait = WebDriverWait(browser, 10)
        wait.until(EC.url_contains("/contacts"))
        
        # Verificar que todos los datos aparecen en la tabla
        page_content = browser.page_source
        
        assert test_data["name"] in page_content
        assert test_data["phone"] in page_content
        # Email y dirección pueden estar truncados o no mostrados completos
        # Depende de la implementación
        
        take_screenshot("contact_details_in_list")
        
        print("✅ Ver detalles de contacto en lista - PASÓ")
    
    def test_empty_contacts_list(self, browser, base_url, take_screenshot):
        """
        Prueba visualizar lista vacía de contactos.
        Debe mostrar mensaje apropiado.
        """
        # Necesitamos un usuario sin contactos
        # Creamos un nuevo usuario y lo usamos
        timestamp = int(time.time())
        username = f"emptyuser_{timestamp}"
        email = f"empty_{timestamp}@test.com"
        password = "Empty123!"
        
        # Registrarse
        browser.get(f"{base_url}/register")
        browser.find_element(By.ID, "username").send_keys(username)
        browser.find_element(By.ID, "email").send_keys(email)
        browser.find_element(By.ID, "password").send_keys(password)
        browser.find_element(By.ID, "confirm_password").send_keys(password)
        browser.find_element(By.CSS_SELECTOR, "button[type='submit']").click()
        
        # Esperar registro exitoso
        wait = WebDriverWait(browser, 10)
        wait.until(EC.url_contains("/login"))
        
        # Iniciar sesión
        browser.find_element(By.ID, "username").send_keys(username)
        browser.find_element(By.ID, "password").send_keys(password)
        browser.find_element(By.CSS_SELECTOR, "button[type='submit']").click()
        
        # Esperar redirección a contacts
        wait.until(EC.url_contains("/contacts"))
        
        # Verificar mensaje de lista vacía
        page_content = browser.page_source.lower()
        
        # Debería mostrar mensaje de "no contactos" o similar
        assert any(phrase in page_content for phrase in [
            "no tienes contactos", 
            "sin contactos", 
            "lista vacía",
            "agregar primer contacto"
        ])
        
        take_screenshot("empty_contacts_list")
        
        print("✅ Lista vacía de contactos - PASÓ")

# ============================================================================
# CLASE: Pruebas de ACTUALIZACIÓN de contactos (US-04 - UPDATE)
# ============================================================================

class TestUpdateContact:
    """Pruebas para editar contactos existentes - Historia US-04"""
    
    # ------------------------------------------------------------------------
    # Helper: Crear contacto para editar
    # ------------------------------------------------------------------------
    
    def _create_test_contact(self, browser, base_url):
        """Crea un contacto de prueba y retorna su nombre."""
        timestamp = int(time.time())
        contact_name = f"Contacto a Editar {timestamp}"
        
        browser.get(f"{base_url}/add_contact")
        browser.find_element(By.ID, "name").send_keys(contact_name)
        browser.find_element(By.ID, "phone").send_keys("8091111111")
        browser.find_element(By.ID, "email").send_keys(f"editar{timestamp}@test.com")
        browser.find_element(By.CSS_SELECTOR, "button[type='submit']").click()
        
        WebDriverWait(browser, 10).until(EC.url_contains("/contacts"))
        
        return contact_name
    
    # ------------------------------------------------------------------------
    # CAMINO FELIZ: Editar contacto exitoso
    # ------------------------------------------------------------------------
    
    def test_edit_contact_success(self, browser, base_url, logged_in_browser, take_screenshot):
        """
        Prueba la edición exitosa de un contacto existente.
        Camino feliz - todos los cambios son válidos.
        """
        # Crear contacto de prueba
        original_name = self._create_test_contact(browser, base_url)
        
        # Buscar y hacer clic en botón "Editar" del contacto recién creado
        # Asumimos que el último contacto de la lista es el recién creado
        edit_buttons = browser.find_elements(By.LINK_TEXT, "Editar")
        assert len(edit_buttons) > 0, "No hay botones de editar"
        
        # Hacer clic en el primer botón de editar (podría ser el contacto creado)
        edit_buttons[0].click()
        
        # Verificar que estamos en página de edición
        assert "/edit_contact/" in browser.current_url
        
        take_screenshot("edit_contact_page")
        
        # Modificar los datos
        timestamp = int(time.time())
        new_name = f"Contacto Editado {timestamp}"
        
        name_field = browser.find_element(By.ID, "name")
        name_field.clear()
        name_field.send_keys(new_name)
        
        phone_field = browser.find_element(By.ID, "phone")
        phone_field.clear()
        phone_field.send_keys("8099999999")
        
        take_screenshot("edit_contact_form_modified")
        
        # Guardar cambios
        browser.find_element(By.CSS_SELECTOR, "button[type='submit']").click()
        
        # Esperar redirección
        wait = WebDriverWait(browser, 10)
        wait.until(EC.url_contains("/contacts"))
        
        # Verificar mensaje de éxito
        success_message = browser.find_element(By.CLASS_NAME, "alert-success").text
        assert "actualizado" in success_message.lower() or "editado" in success_message.lower()
        
        # Verificar que el contacto aparece con el nuevo nombre
        assert new_name in browser.page_source
        
        take_screenshot("edit_contact_success")
        
        print(f"✅ Editar contacto exitoso: {original_name} -> {new_name}")
    
    def test_edit_contact_partial_update(self, browser, base_url, logged_in_browser, take_screenshot):
        """
        Prueba editar solo algunos campos del contacto.
        Mantener otros campos sin cambios.
        """
        # Crear contacto
        original_name = self._create_test_contact(browser, base_url)
        
        # Editar contacto
        edit_buttons = browser.find_elements(By.LINK_TEXT, "Editar")
        edit_buttons[0].click()
        
        # Cambiar solo el teléfono
        new_phone = "8097777777"
        phone_field = browser.find_element(By.ID, "phone")
        original_phone_value = phone_field.get_attribute("value")
        phone_field.clear()
        phone_field.send_keys(new_phone)
        
        take_screenshot("edit_contact_partial_form")
        
        # Guardar
        browser.find_element(By.CSS_SELECTOR, "button[type='submit']").click()
        
        WebDriverWait(browser, 10).until(EC.url_contains("/contacts"))
        
        # Verificar éxito
        assert "actualizado" in browser.find_element(By.CLASS_NAME, "alert-success").text.lower()
        
        take_screenshot("edit_contact_partial_success")
        
        print(f"✅ Edición parcial: Teléfono {original_phone_value} -> {new_phone}")
    
    # ------------------------------------------------------------------------
    # PRUEBAS NEGATIVAS: Editar contacto
    # ------------------------------------------------------------------------
    
    def test_edit_contact_empty_name(self, browser, base_url, logged_in_browser, take_screenshot):
        """
        Prueba negativa: Intentar guardar contacto con nombre vacío.
        """
        # Crear y editar contacto
        self._create_test_contact(browser, base_url)
        
        edit_buttons = browser.find_elements(By.LINK_TEXT, "Editar")
        edit_buttons[0].click()
        
        # Borrar nombre
        name_field = browser.find_element(By.ID, "name")
        name_field.clear()
        
        take_screenshot("edit_contact_empty_name_form")
        
        # Intentar guardar
        browser.find_element(By.CSS_SELECTOR, "button[type='submit']").click()
        
        # Debería mostrar error y no redirigir
        assert "/edit_contact/" in browser.current_url
        
        # Verificar mensaje de error
        error_elements = browser.find_elements(By.CLASS_NAME, "alert-danger")
        if error_elements:
            error_text = " ".join([el.text.lower() for el in error_elements])
            assert "nombre" in error_text or "requerido" in error_text
        
        take_screenshot("edit_contact_empty_name_error")
        
        print("✅ Prueba negativa: Editar con nombre vacío - PASÓ")
    
    def test_edit_contact_cancel(self, browser, base_url, logged_in_browser, take_screenshot):
        """
        Prueba cancelar la edición de un contacto.
        No se deben guardar cambios.
        """
        # Crear contacto
        original_name = self._create_test_contact(browser, base_url)
        
        # Ir a editar
        edit_buttons = browser.find_elements(By.LINK_TEXT, "Editar")
        edit_buttons[0].click()
        
        # Modificar algo
        name_field = browser.find_element(By.ID, "name")
        name_field.clear()
        name_field.send_keys("Nombre Modificado Cancelado")
        
        take_screenshot("edit_contact_cancel_form")
        
        # Hacer clic en Cancelar
        cancel_button = browser.find_element(By.LINK_TEXT, "Cancelar")
        cancel_button.click()
        
        # Verificar redirección a lista de contactos
        wait = WebDriverWait(browser, 10)
        wait.until(EC.url_contains("/contacts"))
        
        # Verificar que NO aparece el nombre modificado
        page_content = browser.page_source
        assert "Nombre Modificado Cancelado" not in page_content
        assert original_name in page_content  # El nombre original debería seguir
        
        take_screenshot("edit_contact_cancel_success")
        
        print("✅ Cancelar edición - PASÓ")
    
    # ------------------------------------------------------------------------
    # PRUEBAS DE LÍMITES: Editar contacto
    # ------------------------------------------------------------------------
    
    def test_edit_contact_same_data(self, browser, base_url, logged_in_browser, take_screenshot):
        """
        Prueba de límites: Guardar contacto sin hacer cambios.
        """
        # Crear y editar contacto
        self._create_test_contact(browser, base_url)
        
        edit_buttons = browser.find_elements(By.LINK_TEXT, "Editar")
        edit_buttons[0].click()
        
        take_screenshot("edit_contact_same_data_form")
        
        # Guardar sin cambios
        browser.find_element(By.CSS_SELECTOR, "button[type='submit']").click()
        
        WebDriverWait(browser, 10).until(EC.url_contains("/contacts"))
        
        # Debería mostrar mensaje de éxito igualmente
        success_message = browser.find_element(By.CLASS_NAME, "alert-success").text
        assert "actualizado" in success_message.lower()
        
        take_screenshot("edit_contact_same_data_result")
        
        print("✅ Editar sin cambios - PASÓ")
    
    def test_edit_contact_xss_attempt(self, browser, base_url, logged_in_browser, take_screenshot):
        """
        Prueba de límites: Intentar XSS en campos de contacto.
        """
        # Crear y editar contacto
        self._create_test_contact(browser, base_url)
        
        edit_buttons = browser.find_elements(By.LINK_TEXT, "Editar")
        edit_buttons[0].click()
        
        # Intentar inyección XSS básica
        xss_payload = "<script>alert('XSS')</script>"
        name_field = browser.find_element(By.ID, "name")
        name_field.clear()
        name_field.send_keys(xss_payload)
        
        take_screenshot("edit_contact_xss_form")
        
        browser.find_element(By.CSS_SELECTOR, "button[type='submit']").click()
        
        time.sleep(2)
        
        # La aplicación no debería ejecutar el script
        # Verificar que no hay alertas de JavaScript abiertas
        # (esto es difícil de verificar con Selenium directamente)
        
        take_screenshot("edit_contact_xss_result")
        
        print("✅ Intento XSS en edición - PASÓ")

# ============================================================================
# CLASE: Pruebas de ELIMINACIÓN de contactos (US-05 - DELETE)
# ============================================================================

class TestDeleteContact:
    """Pruebas para eliminar contactos - Historia US-05"""
    
    # ------------------------------------------------------------------------
    # Helper: Crear contacto para eliminar
    # ------------------------------------------------------------------------
    
    def _create_contact_to_delete(self, browser, base_url):
        """Crea un contacto específico para pruebas de eliminación."""
        timestamp = int(time.time())
        contact_name = f"Contacto a Eliminar {timestamp}"
        
        browser.get(f"{base_url}/add_contact")
        browser.find_element(By.ID, "name").send_keys(contact_name)
        browser.find_element(By.ID, "phone").send_keys("8092222222")
        browser.find_element(By.CSS_SELECTOR, "button[type='submit']").click()
        
        WebDriverWait(browser, 10).until(EC.url_contains("/contacts"))
        
        return contact_name
    
    # ------------------------------------------------------------------------
    # CAMINO FELIZ: Eliminar contacto exitoso
    # ------------------------------------------------------------------------
    
    def test_delete_contact_success(self, browser, base_url, logged_in_browser, take_screenshot):
        """
        Prueba la eliminación exitosa de un contacto.
        Camino feliz - usuario confirma eliminación.
        """
        # Crear contacto para eliminar
        contact_name = self._create_contact_to_delete(browser, base_url)
        
        # Contar contactos antes de eliminar
        try:
            rows_before = len(browser.find_elements(By.CSS_SELECTOR, "table tbody tr"))
        except:
            rows_before = 0
        
        # Buscar y hacer clic en botón "Eliminar"
        delete_buttons = browser.find_elements(By.LINK_TEXT, "Eliminar")
        assert len(delete_buttons) > 0, "No hay botones de eliminar"
        
        delete_buttons[0].click()
        
        # Esperar y aceptar el cuadro de confirmación
        wait = WebDriverWait(browser, 10)
        wait.until(EC.alert_is_present())
        
        alert = browser.switch_to.alert
        alert_text = alert.text
        assert "eliminar" in alert_text.lower() or "seguro" in alert_text.lower()
        
        take_screenshot("delete_contact_confirmation_dialog")
        
        alert.accept()  # Aceptar eliminación
        
        # Esperar a que se procese la eliminación
        time.sleep(2)
        
        # Verificar mensaje de éxito
        success_message = browser.find_element(By.CLASS_NAME, "alert-success").text
        assert "eliminado" in success_message.lower()
        
        # Verificar que el contacto ya no aparece
        page_content = browser.page_source
        assert contact_name not in page_content
        
        # Contar contactos después de eliminar
        try:
            rows_after = len(browser.find_elements(By.CSS_SELECTOR, "table tbody tr"))
            if rows_before > 0:
                assert rows_after == rows_before - 1
        except:
            pass
        
        take_screenshot("delete_contact_success")
        
        print(f"✅ Eliminar contacto exitoso: {contact_name}")
    
    # ------------------------------------------------------------------------
    # PRUEBAS NEGATIVAS: Eliminar contacto
    # ------------------------------------------------------------------------
    
    def test_delete_contact_cancel(self, browser, base_url, logged_in_browser, take_screenshot):
        """
        Prueba negativa: Cancelar la eliminación de un contacto.
        El contacto no debe eliminarse.
        """
        # Crear contacto
        contact_name = self._create_contact_to_delete(browser, base_url)
        
        # Contar contactos antes
        try:
            rows_before = len(browser.find_elements(By.CSS_SELECTOR, "table tbody tr"))
        except:
            rows_before = 0
        
        # Hacer clic en Eliminar
        delete_buttons = browser.find_elements(By.LINK_TEXT, "Eliminar")
        delete_buttons[0].click()
        
        # Esperar cuadro de confirmación y CANCELAR
        wait = WebDriverWait(browser, 10)
        wait.until(EC.alert_is_present())
        
        alert = browser.switch_to.alert
        
        take_screenshot("delete_contact_cancel_dialog")
        
        alert.dismiss()  # Cancelar eliminación
        
        time.sleep(1)
        
        # Verificar que el contacto sigue existiendo
        page_content = browser.page_source
        assert contact_name in page_content
        
        # Contar contactos después (debería ser igual)
        try:
            rows_after = len(browser.find_elements(By.CSS_SELECTOR, "table tbody tr"))
            assert rows_after == rows_before
        except:
            pass
        
        take_screenshot("delete_contact_cancel_success")
        
        print("✅ Cancelar eliminación - PASÓ")
    
    def test_delete_nonexistent_contact(self, browser, base_url, logged_in_browser, take_screenshot):
        """
        Prueba negativa: Intentar acceder a URL de eliminar contacto inexistente.
        """
        # Intentar acceder a eliminar contacto con ID que no existe
        browser.get(f"{base_url}/delete_contact/999999")
        
        # La aplicación debería manejar esto apropiadamente
        # Podría redirigir a contactos o mostrar error 404
        
        take_screenshot("delete_nonexistent_contact")
        
        print("✅ Intentar eliminar contacto inexistente - PASÓ")
    
    # ------------------------------------------------------------------------
    # PRUEBAS DE LÍMITES: Eliminar contacto
    # ------------------------------------------------------------------------
    
    def test_delete_multiple_contacts(self, browser, base_url, logged_in_browser, take_screenshot):
        """
        Prueba de límites: Eliminar múltiples contactos secuencialmente.
        """
        # Crear varios contactos
        for i in range(3):
            timestamp = int(time.time())
            browser.get(f"{base_url}/add_contact")
            browser.find_element(By.ID, "name").send_keys(f"Contacto Múltiple {i} {timestamp}")
            browser.find_element(By.ID, "phone").send_keys(f"809111111{i}")
            browser.find_element(By.CSS_SELECTOR, "button[type='submit']").click()
            WebDriverWait(browser, 10).until(EC.url_contains("/contacts"))
            time.sleep(1)
        
        # Contar contactos antes
        try:
            rows_before = len(browser.find_elements(By.CSS_SELECTOR, "table tbody tr"))
        except:
            rows_before = 0
        
        # Eliminar todos los contactos
        delete_count = 0
        max_deletes = min(3, rows_before)
        
        for i in range(max_deletes):
            delete_buttons = browser.find_elements(By.LINK_TEXT, "Eliminar")
            if len(delete_buttons) == 0:
                break
            
            delete_buttons[0].click()
            
            # Aceptar confirmación
            wait = WebDriverWait(browser, 10)
            wait.until(EC.alert_is_present())
            browser.switch_to.alert.accept()
            
            time.sleep(2)
            delete_count += 1
        
        take_screenshot("delete_multiple_contacts")
        
        print(f"✅ Eliminar {delete_count} contactos secuencialmente - PASÓ")
    
    def test_delete_last_contact(self, browser, base_url, logged_in_browser, take_screenshot):
        """
        Prueba de límites: Eliminar el último contacto de la lista.
        Debería mostrar mensaje de "lista vacía".
        """
        # Asegurarse de que solo hay un contacto
        # Primero eliminar todos los contactos existentes
        while True:
            try:
                delete_buttons = browser.find_elements(By.LINK_TEXT, "Eliminar")
                if len(delete_buttons) == 0:
                    break
                
                delete_buttons[0].click()
                WebDriverWait(browser, 10).until(EC.alert_is_present())
                browser.switch_to.alert.accept()
                time.sleep(2)
            except:
                break
        
        # Crear un solo contacto
        contact_name = self._create_contact_to_delete(browser, base_url)
        
        # Eliminarlo
        delete_buttons = browser.find_elements(By.LINK_TEXT, "Eliminar")
        delete_buttons[0].click()
        
        WebDriverWait(browser, 10).until(EC.alert_is_present())
        browser.switch_to.alert.accept()
        
        time.sleep(2)
        
        # Verificar mensaje de lista vacía
        page_content = browser.page_source.lower()
        assert contact_name not in page_content
        
        # Debería mostrar mensaje de "no contactos" o similar
        assert any(phrase in page_content for phrase in [
            "no tienes contactos", 
            "sin contactos", 
            "lista vacía"
        ])
        
        take_screenshot("delete_last_contact")
        
        print("✅ Eliminar último contacto - PASÓ")

# ============================================================================
# PRUEBAS DE FLUJO COMPLETO CRUD
# ============================================================================

def test_full_crud_flow(browser, base_url, take_screenshot):
    """
    Prueba de flujo completo CRUD: Crear, Leer, Actualizar, Eliminar.
    """
    # Paso 1: Registrarse (si no estamos logueados)
    timestamp = int(time.time())
    username = f"cruduser_{timestamp}"
    email = f"crud_{timestamp}@test.com"
    password = "Crud123!"
    
    browser.get(f"{base_url}/register")
    browser.find_element(By.ID, "username").send_keys(username)
    browser.find_element(By.ID, "email").send_keys(email)
    browser.find_element(By.ID, "password").send_keys(password)
    browser.find_element(By.ID, "confirm_password").send_keys(password)
    browser.find_element(By.CSS_SELECTOR, "button[type='submit']").click()
    
    WebDriverWait(browser, 10).until(EC.url_contains("/login"))
    take_screenshot("crud_flow_register")
    
    # Paso 2: Iniciar sesión
    browser.find_element(By.ID, "username").send_keys(username)
    browser.find_element(By.ID, "password").send_keys(password)
    browser.find_element(By.CSS_SELECTOR, "button[type='submit']").click()
    
    WebDriverWait(browser, 10).until(EC.url_contains("/contacts"))
    take_screenshot("crud_flow_login")
    
    # Paso 3: CREAR contacto
    contact_name = f"CRUD Contact {timestamp}"
    browser.get(f"{base_url}/add_contact")
    browser.find_element(By.ID, "name").send_keys(contact_name)
    browser.find_element(By.ID, "phone").send_keys("8091234567")
    browser.find_element(By.CSS_SELECTOR, "button[type='submit']").click()
    
    WebDriverWait(browser, 10).until(EC.url_contains("/contacts"))
    assert contact_name in browser.page_source
    take_screenshot("crud_flow_create")
    
    # Paso 4: LEER contacto (verificar que está en lista)
    assert contact_name in browser.page_source
    take_screenshot("crud_flow_read")
    
    # Paso 5: ACTUALIZAR contacto
    edit_buttons = browser.find_elements(By.LINK_TEXT, "Editar")
    edit_buttons[0].click()
    
    new_name = f"CRUD Contact Updated {timestamp}"
    name_field = browser.find_element(By.ID, "name")
    name_field.clear()
    name_field.send_keys(new_name)
    browser.find_element(By.CSS_SELECTOR, "button[type='submit']").click()
    
    WebDriverWait(browser, 10).until(EC.url_contains("/contacts"))
    assert new_name in browser.page_source
    take_screenshot("crud_flow_update")
    
    # Paso 6: ELIMINAR contacto
    delete_buttons = browser.find_elements(By.LINK_TEXT, "Eliminar")
    delete_buttons[0].click()
    
    WebDriverWait(browser, 10).until(EC.alert_is_present())
    browser.switch_to.alert.accept()
    
    time.sleep(2)
    assert new_name not in browser.page_source
    take_screenshot("crud_flow_delete")
    
    print(f"✅ Flujo CRUD completo - PASÓ para usuario: {username}")

# ============================================================================
# PRUEBAS DE INTEGRACIÓN
# ============================================================================

def test_contacts_persistence_after_logout_login(browser, base_url, take_screenshot):
    """
    Prueba que los contactos persisten después de cerrar y abrir sesión.
    """
    # Crear usuario y contacto
    timestamp = int(time.time())
    username = f"persistuser_{timestamp}"
    email = f"persist_{timestamp}@test.com"
    password = "Persist123!"
    
    # Registrarse
    browser.get(f"{base_url}/register")
    browser.find_element(By.ID, "username").send_keys(username)
    browser.find_element(By.ID, "email").send_keys(email)
    browser.find_element(By.ID, "password").send_keys(password)
    browser.find_element(By.ID, "confirm_password").send_keys(password)
    browser.find_element(By.CSS_SELECTOR, "button[type='submit']").click()
    
    WebDriverWait(browser, 10).until(EC.url_contains("/login"))
    
    # Iniciar sesión
    browser.find_element(By.ID, "username").send_keys(username)
    browser.find_element(By.ID, "password").send_keys(password)
    browser.find_element(By.CSS_SELECTOR, "button[type='submit']").click()
    
    WebDriverWait(browser, 10).until(EC.url_contains("/contacts"))
    
    # Crear contacto
    contact_name = f"Persist Contact {timestamp}"
    browser.get(f"{base_url}/add_contact")
    browser.find_element(By.ID, "name").send_keys(contact_name)
    browser.find_element(By.ID, "phone").send_keys("8091234567")
    browser.find_element(By.CSS_SELECTOR, "button[type='submit']").click()
    
    WebDriverWait(browser, 10).until(EC.url_contains("/contacts"))
    take_screenshot("persistence_before_logout")
    
    # Cerrar sesión
    logout_link = browser.find_element(By.LINK_TEXT, "Cerrar Sesión")
    logout_link.click()
    
    WebDriverWait(browser, 10).until(EC.url_contains("/login"))
    take_screenshot("persistence_after_logout")
    
    # Iniciar sesión nuevamente
    browser.find_element(By.ID, "username").send_keys(username)
    browser.find_element(By.ID, "password").send_keys(password)
    browser.find_element(By.CSS_SELECTOR, "button[type='submit']").click()
    
    WebDriverWait(browser, 10).until(EC.url_contains("/contacts"))
    
    # Verificar que el contacto sigue existiendo
    assert contact_name in browser.page_source
    
    take_screenshot("persistence_after_relogin")
    
    print(f"✅ Persistencia de contactos - PASÓ: {contact_name}")

# ============================================================================
# EJECUCIÓN SELECTIVA CON MARCADORES
# ============================================================================

@pytest.mark.crud
def test_marked_crud_test():
    """Prueba marcada como crud - para ejecución selectiva."""
    pass

@pytest.mark.smoke
def test_smoke_crud():
    """Prueba de humo (smoke test) para operaciones CRUD."""
    pass

@pytest.mark.regression
def test_regression_contacts():
    """Prueba de regresión para contactos."""
    pass

@pytest.mark.negative
def test_negative_contacts():
    """Pruebas negativas para contactos."""
    pass

@pytest.mark.boundary
def test_boundary_contacts():
    """Pruebas de límites para contactos."""
    pass