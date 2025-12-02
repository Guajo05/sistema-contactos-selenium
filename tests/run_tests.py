#!/usr/bin/env python
"""
Script principal para ejecutar todas las pruebas automatizadas.
Inicia la aplicación Flask y ejecuta las pruebas Selenium con reportes.
"""

import subprocess
import sys
import os
import time
import signal
import threading
import webbrowser
from pathlib import Path

# ============================================================================
# CONFIGURACIÓN
# ============================================================================

BASE_DIR = Path(__file__).parent
REQUIREMENTS_FILE = BASE_DIR / "requirements.txt"
APP_FILE = BASE_DIR / "app.py"
TESTS_DIR = BASE_DIR / "tests"
REPORT_DIR = BASE_DIR / "tests" / "report"
SCREENSHOTS_DIR = BASE_DIR / "tests" / "screenshots"

FLASK_HOST = "localhost"
FLASK_PORT = 5000
FLASK_URL = f"http://{FLASK_HOST}:{FLASK_PORT}"

# ============================================================================
# FUNCIONES AUXILIARES
# ============================================================================

def print_header(text):
    """Imprime un encabezado formateado."""
    print("\n" + "=" * 60)
    print(f"🎯 {text}")
    print("=" * 60)

def print_step(step_num, description):
    """Imprime un paso del proceso."""
    print(f"\n[{step_num}] {description}")

def print_success(message):
    """Imprime un mensaje de éxito."""
    print(f"✅ {message}")

def print_warning(message):
    """Imprime un mensaje de advertencia."""
    print(f"⚠️  {message}")

def print_error(message):
    """Imprime un mensaje de error."""
    print(f"❌ {message}")

def print_info(message):
    """Imprime un mensaje informativo."""
    print(f"ℹ️  {message}")

def check_dependencies():
    """Verifica que todas las dependencias estén instaladas."""
    print_step("1", "Verificando dependencias...")
    
    try:
        import flask
        import selenium
        import pytest
        print_success("Dependencias de Python verificadas")
    except ImportError as e:
        print_error(f"Dependencia faltante: {e}")
        print_info("Instalando dependencias desde requirements.txt...")
        
        try:
            subprocess.run([sys.executable, "-m", "pip", "install", "-r", str(REQUIREMENTS_FILE)], 
                          check=True)
            print_success("Dependencias instaladas correctamente")
        except subprocess.CalledProcessError as e:
            print_error(f"No se pudieron instalar las dependencias: {e}")
            sys.exit(1)
    
    # Verificar que ChromeDriver esté disponible
    try:
        from selenium import webdriver
        from selenium.webdriver.chrome.service import Service
        from webdriver_manager.chrome import ChromeDriverManager
        
        # Intentar instalar ChromeDriver
        ChromeDriverManager().install()
        print_success("ChromeDriver está disponible")
    except Exception as e:
        print_warning(f"Posible problema con ChromeDriver: {e}")
        print_info("Asegúrate de tener Google Chrome instalado")

def create_directories():
    """Crea los directorios necesarios para reportes y capturas."""
    print_step("2", "Creando directorios necesarios...")
    
    directories = [REPORT_DIR, SCREENSHOTS_DIR]
    
    for directory in directories:
        directory.mkdir(parents=True, exist_ok=True)
        print_success(f"Directorio creado: {directory}")

def start_flask_app():
    """
    Inicia la aplicación Flask en un proceso separado.
    
    Returns:
        subprocess.Popen: Proceso de Flask.
    """
    print_step("3", f"Iniciando aplicación Flask en {FLASK_URL}...")
    
    # Configurar variables de entorno para Flask
    env = os.environ.copy()
    env['FLASK_APP'] = str(APP_FILE)
    env['FLASK_ENV'] = 'development'
    
    # Comando para iniciar Flask
    flask_cmd = [
        sys.executable,
        "-m", "flask",
        "run",
        "--host", FLASK_HOST,
        "--port", str(FLASK_PORT),
        "--no-debugger",
        "--no-reload"
    ]
    
    try:
        # Iniciar Flask en un proceso separado
        flask_process = subprocess.Popen(
            flask_cmd,
            env=env,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            bufsize=1,
            universal_newlines=True
        )
        
        # Esperar a que Flask se inicie
        print_info("Esperando que Flask esté listo...")
        
        start_time = time.time()
        max_wait_time = 30  # segundos
        
        while time.time() - start_time < max_wait_time:
            # Verificar si el proceso sigue vivo
            if flask_process.poll() is not None:
                stdout, stderr = flask_process.communicate()
                print_error("Flask se detuvo prematuramente")
                print_error(f"Salida: {stdout}")
                print_error(f"Errores: {stderr}")
                return None
            
            # Intentar conectar a Flask
            try:
                import requests
                response = requests.get(FLASK_URL, timeout=1)
                if response.status_code < 500:
                    print_success(f"Flask está corriendo en {FLASK_URL}")
                    
                    # Mostrar logs iniciales
                    print_info("Logs iniciales de Flask:")
                    for _ in range(5):  # Leer primeras líneas
                        line = flask_process.stdout.readline()
                        if line:
                            print(f"   Flask: {line.strip()}")
                    
                    # Iniciar hilo para leer logs en segundo plano
                    def read_flask_logs(process):
                        while process.poll() is None:
                            line = process.stdout.readline()
                            if line and "GET /" in line:
                                print(f"   Flask: {line.strip()}")
                    
                    log_thread = threading.Thread(
                        target=read_flask_logs,
                        args=(flask_process,),
                        daemon=True
                    )
                    log_thread.start()
                    
                    return flask_process
            except:
                time.sleep(1)
                continue
        
        print_error("Timeout: Flask no respondió en el tiempo esperado")
        flask_process.terminate()
        return None
        
    except Exception as e:
        print_error(f"No se pudo iniciar Flask: {e}")
        return None

def stop_flask_app(flask_process):
    """Detiene la aplicación Flask."""
    if flask_process and flask_process.poll() is None:
        print_info("Deteniendo aplicación Flask...")
        
        try:
            # Intentar terminar amablemente
            flask_process.terminate()
            flask_process.wait(timeout=10)
            print_success("Flask detenido correctamente")
        except subprocess.TimeoutExpired:
            # Forzar detención si no responde
            print_warning("Flask no respondió, forzando detención...")
            flask_process.kill()
            flask_process.wait()
            print_success("Flask detenido forzosamente")

def run_pytest_tests():
    """
    Ejecuta las pruebas con pytest.
    
    Returns:
        int: Código de salida de pytest.
    """
    print_step("4", "Ejecutando pruebas automatizadas con Selenium...")
    
    # Opciones de pytest
    pytest_options = [
        sys.executable, "-m", "pytest",
        str(TESTS_DIR),
        "-v",  # Verbose
        f"--html={REPORT_DIR / 'report.html'}",
        "--self-contained-html",
        "--capture=no",  # Mostrar salida en tiempo real
        "--tb=short",  # Backtrace corto
        "--color=yes",
        "--strict-markers",
        "-rA",  # Mostrar resumen de resultados
    ]
    
    # Ejecutar pytest
    print_info("Comando de pytest:")
    print(f"   {' '.join(pytest_options)}")
    
    try:
        process = subprocess.run(
            pytest_options,
            capture_output=False,
            text=True
        )
        
        return process.returncode
        
    except KeyboardInterrupt:
        print_warning("Pruebas interrumpidas por el usuario")
        return 130
    except Exception as e:
        print_error(f"Error al ejecutar pytest: {e}")
        return 1

def generate_summary_report(exit_code):
    """Genera un resumen de la ejecución."""
    print_step("5", "Generando resumen de resultados...")
    
    report_path = REPORT_DIR / "report.html"
    screenshots_path = SCREENSHOTS_DIR
    
    if report_path.exists():
        print_success(f"Reporte HTML generado: {report_path}")
        print_info(f"   Para verlo: file://{report_path.absolute()}")
    else:
        print_warning("No se generó el reporte HTML")
    
    # Contar capturas de pantalla
    screenshot_count = len(list(screenshots_path.glob("*.png")))
    if screenshot_count > 0:
        print_success(f"Capturas de pantalla: {screenshot_count} archivos en {screenshots_path}")
    else:
        print_warning("No se tomaron capturas de pantalla")
    
    # Mostrar archivos de reporte importantes
    print_info("\nArchivos importantes generados:")
    for file_path in REPORT_DIR.glob("*"):
        if file_path.is_file():
            size_kb = file_path.stat().st_size / 1024
            print(f"   📄 {file_path.name} ({size_kb:.1f} KB)")
    
    # Resumen final
    print_header("RESUMEN FINAL")
    
    if exit_code == 0:
        print_success("🎉 ¡TODAS LAS PRUEBAS PASARON EXITOSAMENTE!")
    else:
        print_error("😞 ALGUNAS PRUEBAS FALLARON")
    
    return exit_code

def open_report_in_browser():
    """Abre el reporte HTML en el navegador predeterminado."""
    report_path = REPORT_DIR / "report.html"
    
    if report_path.exists():
        print_info("Abriendo reporte en el navegador...")
        try:
            webbrowser.open(f"file://{report_path.absolute()}")
        except:
            print_warning("No se pudo abrir el reporte automáticamente")
            print_info(f"Abre manualmente: file://{report_path.absolute()}")
    else:
        print_warning("No hay reporte para abrir")

def cleanup():
    """Limpia archivos temporales y procesos."""
    print_info("Realizando limpieza...")
    
    # Detener cualquier proceso de Flask residual
    try:
        # En Linux/Mac
        if sys.platform != "win32":
            subprocess.run(["pkill", "-f", "flask run"], 
                          stdout=subprocess.DEVNULL, 
                          stderr=subprocess.DEVNULL)
        # En Windows
        else:
            subprocess.run(["taskkill", "/F", "/IM", "python.exe", "/T"], 
                          stdout=subprocess.DEVNULL, 
                          stderr=subprocess.DEVNULL)
    except:
        pass

# ============================================================================
# FUNCIÓN PRINCIPAL
# ============================================================================

def main():
    """Función principal que coordina toda la ejecución."""
    print_header("SISTEMA DE PRUEBAS AUTOMATIZADAS CON SELENIUM")
    print_info(f"Directorio del proyecto: {BASE_DIR}")
    
    try:
        # Configuración inicial
        check_dependencies()
        create_directories()
        
        # Iniciar Flask
        flask_process = start_flask_app()
        if not flask_process:
            print_error("No se puede continuar sin Flask")
            sys.exit(1)
        
        # Pequeña pausa para asegurar que Flask esté completamente listo
        time.sleep(2)
        
        # Ejecutar pruebas
        exit_code = run_pytest_tests()
        
        # Detener Flask
        stop_flask_app(flask_process)
        
        # Generar resumen
        generate_summary_report(exit_code)
        
        # Abrir reporte
        if exit_code == 0:
            open_report_in_browser()
        
        # Limpiar
        cleanup()
        
        # Salir con el código apropiado
        sys.exit(exit_code)
        
    except KeyboardInterrupt:
        print_warning("\nEjecución interrumpida por el usuario")
        cleanup()
        sys.exit(130)
    except Exception as e:
        print_error(f"Error inesperado: {e}")
        import traceback
        traceback.print_exc()
        cleanup()
        sys.exit(1)

# ============================================================================
# EJECUCIÓN DIRECTA
# ============================================================================

if __name__ == "__main__":
    main()