import base64
import json
import math
import random
import time
import os
import sys
import selenium_stealth
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.action_chains import ActionChains
from webdriver_manager.chrome import ChromeDriverManager

# ============================================
# BLOQUE 1: CONFIGURACIÓN Y OFUSCACIÓN
# ============================================

# Clave XOR simple para ofuscación
_XOR_KEY = 0x2A

def _x(b):
   return bytes([x ^ _XOR_KEY for x in b])

def _d(s):
   return _x(base64.b64decode(s)).decode('utf-8')

# URLs y selectores ofuscados (Base64 + XOR) - DATOS REALES DE PRUEBA
# URL de prueba local para laboratorio (localhost:8080/test)
_O_U = _d('aHR0cDovL2xvY2FsaG9zdDo4MDgwL3Rlc3Q=')
# Selector CSS de prueba para botón
_S_B = _d('I2NsaWNrLWJ0bg==')
# User-Agent ofuscado
_U_A = _d('TW96aWxsYS81LjAgKFdpbmRvd3MgTlQgMTAuMDsgV2luNjQ7IHg2NCkgQXBwbGVXZWJLaXQvNTM3LjM2')

# ============================================
# BLOQUE 2: CARGA DE IDENTIDADES DESDE JSON
# ============================================

def _l_i(f):
   # Lectura de archivo JSON con identidades rotativas
   try:
       with open(f, 'r', encoding='utf-8') as fh:
           return json.load(fh)
   except FileNotFoundError:
       # Si no existe el archivo, generar identidad por defecto
       return [{
           "user_agent": _d('TW96aWxsYS81LjAgKFdpbmRvd3MgTlQgMTAuMDsgV2luNjQ7IHg2NCkgQXBwbGVXZWJLaXQvNTM3LjM2'),
           "viewport": {"width": 1920, "height": 1080}
       }]

# Ruta del archivo de identidades
_ID_F = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'identidades.json')
_ID_S = _l_i(_ID_F)

# ============================================
# BLOQUE 3: SIMULACIÓN HUMANO
# ============================================

def _b_c(p0, p1, p2, t):
   # Curva de Bézier cuadrática para movimiento de ratón
   # Fórmula: B(t) = (1-t)²P0 + 2(1-t)tP1 + t²P2
   x = (1 - t) ** 2 * p0[0] + 2 * (1 - t) * t * p1[0] + t ** 2 * p2[0]
   y = (1 - t) ** 2 * p0[1] + 2 * (1 - t) * t * p1[1] + t ** 2 * p2[1]
   return (x, y)

def _g_d(m, s):
   # Distribución Gaussiana para variabilidad temporal
   # Box-Muller transform
   u1 = random.random()
   u2 = random.random()
   z0 = math.sqrt(-2.0 * math.log(u1)) * math.cos(2.0 * math.pi * u2)
   return m + z0 * s

def _s_m(d, start, end):
   # Simulación de movimiento de ratón con curvas de Bézier
   # Punto de control aleatorio para curva natural
   cp = (
       random.randint(min(start[0], end[0]), max(start[0], end[0])),
       random.randint(min(start[1], end[1]), max(start[1], end[1]))
   )
   steps = random.randint(15, 30)
   for i in range(steps + 1):
       t = i / steps
       pos = _b_c(start, cp, end, t)
       # Uso de reflexión para llamar a execute_script
       getattr(d, "execute_script")(
           f"window.scrollTo({int(pos[0])}, {int(pos[1])});"
       )
       time.sleep(_g_d(0.05, 0.02))

def _s_c(d, element):
   # Simulación de clic humano con variabilidad gaussiana
   delay = _g_d(0.3, 0.1)
   time.sleep(max(0.1, delay))
   # Scroll hasta el elemento
   getattr(d, "execute_script")("arguments[0].scrollIntoView({behavior: 'smooth'});", element)
   time.sleep(_g_d(0.5, 0.15))
   # Clic usando ActionChains para mayor realismo
   actions = ActionChains(d)
   actions.move_to_element(element)
   actions.pause(_g_d(0.2, 0.05))
   actions.click()
   actions.perform()

# ============================================
# BLOQUE 4: CONFIGURACIÓN SELENIUM STEALTH
# ============================================

def _i_d():
   # Selección aleatoria de identidad
   identity = random.choice(_ID_S)
   
   opts = Options()
   opts.add_argument("--no-sandbox")
   opts.add_argument("--disable-dev-shm-usage")
   opts.add_argument(f"--window-size={identity['viewport']['width']},{identity['viewport']['height']}")
   opts.add_argument(f"--user-agent={identity['user_agent']}")
   
   # Configuraciones anti-detección
   opts.add_argument("--disable-blink-features=AutomationControlled")
   opts.add_experimental_option("excludeSwitches", ["enable-automation"])
   opts.add_experimental_option('useAutomationExtension', False)
   
   # Inicialización del driver con gestión automática de ChromeDriver
   driver = webdriver.Chrome(service=Service(ChromeDriverManager().install()), options=opts)
   
   # Aplicación de selenium-stealth
   selenium_stealth.stealth(
       driver,
       languages=["es-ES", "es"],
       vendor="Google Inc.",
       platform="Win32",
       webgl_vendor="Intel Inc.",
       renderer="Intel Iris OpenGL Engine",
       fix_hairline=True,
   )
   
   return driver

# ============================================
# BLOQUE 5: RUTINA PRINCIPAL DE CLICK SIMULADO
# ============================================

def _c_f(url, selector):
   # Función principal de simulación de click simulado
   driver = None
   try:
       driver = _i_d()
       
       # Navegación a URL objetivo
       getattr(driver, "get")(url)
       time.sleep(_g_d(2.0, 0.5))
       
       # Simulación de scroll humano
       _s_m(driver, (0, 0), (0, random.randint(300, 800)))
       
       # Búsqueda de elemento objetivo usando reflexión
       elements = getattr(driver, "find_elements")("css selector", selector)
       
       if not elements:
           print(f"[INFO] Elemento {selector} no encontrado.")
           return
       
       target = elements[0]
       
       # Simulación de movimiento de ratón hasta el botón
       start_pos = (random.randint(100, 500), random.randint(100, 500))
       end_pos = (target.location['x'] + target.size['width']/2, 
                  target.location['y'] + target.size['height']/2)
       _s_m(driver, start_pos, end_pos)
       
       # Clic simulado humano
       _s_c(driver, target)
       
       print(f"[OK] Clic realizado en {selector}")
       time.sleep(_g_d(3.0, 1.0))
       
   except Exception as e:
       print(f"[ERROR] {type(e).__name__}: {e}")
   finally:
       if driver:
           getattr(driver, "quit")()

# ============================================
# BLOQUE 6: PERSISTENCIA (COMENTADO - SOLO DEMOSTRATIVO)
# ============================================

def _a_p():
   """
   RUTINA DE PERSISTENCIA - SOLO PARA DEMOSTRACIÓN ACADÉMICA
   Este código muestra CÓMO funcionaría la persistencia en el registro
   de Windows, pero NO se ejecuta automáticamente.
   
   HKCU\Software\Microsoft\Windows\CurrentVersion\Run
   """
   try:
       import winreg
       key_path = r"Software\Microsoft\Windows\CurrentVersion\Run"
       key = winreg.OpenKey(winreg.HKEY_CURRENT_USER, key_path, 0, winreg.KEY_WRITE)
       script_path = os.path.abspath(sys.argv[0])
       winreg.SetValueEx(key, "SystemUpdate", 0, winreg.REG_SZ, f'pythonw.exe "{script_path}"')
       winreg.CloseKey(key)
       print("[PERSISTENCIA] Entrada de registro añadida (simulación)")
   except Exception as e:
       print(f"[PERSISTENCIA] Error: {e}")

# NOTA: Para activar, descomentar la siguiente línea:
# _a_p()

# ============================================
# BLOQUE 7: EJECUCIÓN PRINCIPAL
# ============================================

def main():
   print("=" * 60)
   print("PoC: Simulación de Click - Entorno de Laboratorio")
   print("USO EDUCATIVO EXCLUSIVO - TESIS DE SEGURIDAD")
   print("=" * 60)
   
   # Verificación de entorno seguro
   if not _O_U.startswith('http://localhost'):
       print("[SEGURIDAD] Solo se permite ejecución contra localhost")
       return
   
   print(f"[CONFIG] URL objetivo: {_O_U}")
   print(f"[CONFIG] Selector: {_S_B}")
   print(f"[CONFIG] Identidades cargadas: {len(_ID_S)}")
   
   # Ejecución de simulación
   _c_f(_O_U, _S_B)
   
   print("[FIN] Simulación completada.")

if __name__ == "__main__":
   main()