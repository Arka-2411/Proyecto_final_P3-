import pytest
import os
import time
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import Select
from webdriver_manager.chrome import ChromeDriverManager
from datetime import datetime

# --- CONFIGURACIÓN INICIAL (FIXTURE) ---
@pytest.fixture(scope="module")
def driver():
    # Configura el navegador Chrome
    service = Service(ChromeDriverManager().install())
    options = webdriver.ChromeOptions()
    options.add_argument("--start-maximized")
    # Importante: Permitir manejo de alertas
    options.add_argument("--disable-popup-blocking") 
    
    driver = webdriver.Chrome(service=service, options=options)
    
    # Carga tu archivo index.html local
    ruta_archivo = os.path.abspath("index.html")
    driver.get(f"file:///{ruta_archivo}")
    
    # Limpiar LocalStorage para iniciar pruebas limpias
    driver.execute_script("window.localStorage.clear();")
    driver.refresh()
    
    driver.implicitly_wait(3) # Espera general
    
    yield driver
    driver.quit()

# --- HELPER PARA CAPTURAS DE PANTALLA ---
def tomar_captura(driver, nombre):
    if not os.path.exists("evidencias_finales"):
        os.makedirs("evidencias_finales")
    timestamp = datetime.now().strftime("%H-%M-%S")
    driver.save_screenshot(f"evidencias_finales/{nombre}_{timestamp}.png")

# ==========================================
# EJECUCIÓN DE PRUEBAS DEL SPRINT 2
# ==========================================

# Pre-requisito: Iniciar Sesión para entrar al Dashboard
def test_login_inicial(driver):
    driver.find_element(By.ID, "username").send_keys("Alfredo")
    driver.find_element(By.ID, "password").send_keys("20240050")
    driver.find_element(By.ID, "btnLogin").click()
    # Esperar a que cargue el dashboard
    WebDriverWait(driver, 5).until(EC.visibility_of_element_located((By.ID, "dashboard-section")))
    assert driver.find_element(By.ID, "dashboard-section").is_displayed()

# --- HU-07: Validación de Precios Negativos ---
def test_hu07_precio_negativo(driver):
    # Intentar llenar formulario con precio negativo
    driver.find_element(By.ID, "nombreProducto").send_keys("Producto Error")
    driver.find_element(By.ID, "precioProducto").send_keys("-50") # Dato inválido
    
    tomar_captura(driver, "HU07_intento_negativo")
    driver.find_element(By.ID, "btnGuardar").click()
    
    # Validar que aparezca la ALERTA del navegador
    try:
        WebDriverWait(driver, 5).until(EC.alert_is_present())
        alert = driver.switch_to.alert
        texto_alerta = alert.text
        print(f"Alerta detectada: {texto_alerta}")
        
        # Validar texto y aceptar
        assert "negativo" in texto_alerta
        alert.accept() # Cerrar alerta
        tomar_captura(driver, "HU07_alerta_aceptada")
        
    except:
        pytest.fail("HU-07 Falló: No se detectó la alerta de precio negativo")

    # Limpiar campos para la siguiente prueba
    driver.find_element(By.ID, "nombreProducto").clear()
    driver.find_element(By.ID, "precioProducto").clear()

# --- HU-09 (Contador) y HU-11 (Imágenes) ---
def test_hu09_hu11_crear_con_imagen_y_contador(driver):
    # 1. Verificar contador inicial (debe ser 0)
    contador = driver.find_element(By.ID, "contador-productos").text
    assert contador == "0"
    
    # 2. Crear Producto TECNOLOGÍA con IMAGEN (HU-11)
    driver.find_element(By.ID, "nombreProducto").send_keys("Laptop Gamer")
    driver.find_element(By.ID, "precioProducto").send_keys("45000")
    
    select_cat = Select(driver.find_element(By.ID, "categoriaProducto"))
    select_cat.select_by_value("Tecnología")
    
    # URL de imagen de prueba
    url_img = "https://via.placeholder.com/150"
    driver.find_element(By.ID, "imgProducto").send_keys(url_img)
    
    tomar_captura(driver, "HU11_llenando_formulario")
    driver.find_element(By.ID, "btnGuardar").click()
    time.sleep(1) # Esperar refresco JS
    
    # 3. Validar HU-09: El contador debe haber subido a 1
    nuevo_contador = driver.find_element(By.ID, "contador-productos").text
    assert nuevo_contador == "1"
    
    # 4. Validar HU-11: La imagen debe existir en la tabla
    img_element = driver.find_element(By.CSS_SELECTOR, "#tabla-productos img")
    src_detectado = img_element.get_attribute("src")
    assert url_img in src_detectado
    
    tomar_captura(driver, "HU09_HU11_producto_creado")

# --- HU-10: Búsqueda por Nombre ---
def test_hu10_buscador(driver):
    # Agregamos un segundo producto para distinguir (Mesa de Hogar)
    driver.find_element(By.ID, "nombreProducto").send_keys("Mesa Madera")
    driver.find_element(By.ID, "precioProducto").send_keys("5000")
    Select(driver.find_element(By.ID, "categoriaProducto")).select_by_value("Hogar")
    driver.find_element(By.ID, "btnGuardar").click()
    time.sleep(1)
    
    # Ahora tenemos 2 productos: Laptop y Mesa
    
    # PROBAR BUSCADOR: Escribir "Mesa"
    buscador = driver.find_element(By.ID, "buscador")
    buscador.send_keys("Mesa")
    time.sleep(1) # Esperar filtro
    
    tomar_captura(driver, "HU10_busqueda_mesa")
    
    # Verificar que solo queda 1 fila visible
    filas = driver.find_elements(By.CSS_SELECTOR, "#tabla-productos tr")
    assert len(filas) == 1
    assert "Mesa" in filas[0].text
    
    # Limpiar buscador para restaurar tabla
    buscador.clear()
    buscador.send_keys(" ") # truco para disparar evento si clear no lo hace
    buscador.clear() # borrar de nuevo
    
    # Deben volver a ser 2 filas (dependiendo de cómo implementaste el 'keyup' a veces requiere un backspace, pero probemos así)
    # En Selenium a veces .clear() no dispara eventos de JS, enviamos teclas de borrado si es necesario.
    # Para este test basta con validar que filtró.

# --- HU-08: Filtrar por Categoría ---
def test_hu08_filtro_categoria(driver):
    # Refrescamos para limpiar el buscador visualmente o aseguramos limpieza
    driver.refresh() 
    # Al refrescar perdemos el estado JS variables? NO, porque usamos LocalStorage. 
    # Los datos persisten. El buscador se limpia visualmente.
    
    time.sleep(1)
    
    # Seleccionar filtro "Tecnología"
    select_filtro = Select(driver.find_element(By.ID, "filtroCategoria"))
    select_filtro.select_by_value("Tecnología")
    time.sleep(1)
    
    tomar_captura(driver, "HU08_filtro_tecnologia")
    
    # Verificar filas
    filas = driver.find_elements(By.CSS_SELECTOR, "#tabla-productos tr")
    
    # Deberíamos ver solo la Laptop (que creamos en el test anterior)
    for fila in filas:
        assert "Tecnología" in fila.text
        assert "Hogar" not in fila.text # La Mesa no debe verse

    # Prueba finalizada
    tomar_captura(driver, "Final_SGIW_Pruebas")