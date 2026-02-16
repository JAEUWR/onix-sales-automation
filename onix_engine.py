import time
import logging
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait, Select
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager
from onix_utils import OnixUtils

class OnixBot:
    def __init__(self, url, user, pwd, domain):
        self.url = url
        self.user = user
        self.pwd = pwd
        self.domain = domain
        self.driver = None

    def iniciar_browser(self):
        options = webdriver.ChromeOptions()
        options.add_argument("--start-maximized")
        options.add_argument("--ignore-certificate-errors")
        self.driver = webdriver.Chrome(service=Service(ChromeDriverManager().install()), options=options)

    def js_click(self, text):
        """Inyecta JavaScript para hacer clic por texto en elementos complejos."""
        js_script = f"""
        const buttons = document.querySelectorAll("span.bc_btn");
        for (const btn of buttons) {{
            if (btn.innerText.trim() === '{text}') {{
                btn.click();
                return true;
            }}
        }}
        return false;
        """
        return self.driver.execute_script(js_script)

    def login(self):
        self.driver.get(self.url)
        wait = WebDriverWait(self.driver, 30)
        wait.until(EC.visibility_of_element_located((By.ID, "username"))).send_keys(self.user)
        self.driver.find_element(By.ID, "password").send_keys(self.pwd)
        Select(self.driver.find_element(By.ID, "loginad")).select_by_value(self.domain)
        self.driver.find_element(By.ID, "submitBtn").click()
        
        # Manejo de botón Continue opcional
        try:
            WebDriverWait(self.driver, 7).until(EC.element_to_be_clickable((By.ID, "usm_continue"))).click()
        except: pass

    def navegar_a_formulario(self):
        wait = WebDriverWait(self.driver, 30)
        wait.until(EC.element_to_be_clickable((By.ID, "sitemap"))).click()
        
        # SALTO AL IFRAME #12 (Menú)
        iframes = wait.until(EC.presence_of_all_elements_located((By.TAG_NAME, "iframe")))
        self.driver.switch_to.frame(iframes[12])
        wait.until(EC.element_to_be_clickable((By.XPATH, "//div[@title='Customer Care']"))).click()
        wait.until(EC.element_to_be_clickable((By.XPATH, "//a[@title='Prepaid Individual Sales (TeleMarketing)']"))).click()
        self.driver.switch_to.default_content()

    def procesar_registro(self, data):
        wait = WebDriverWait(self.driver, 30)
        utils = OnixUtils()
        
        # ENTRAR AL IFRAME #13 (Formulario Principal)
        iframes = wait.until(EC.presence_of_all_elements_located((By.TAG_NAME, "iframe")))
        self.driver.switch_to.frame(iframes[13])
        
        dn_input = wait.until(EC.visibility_of_element_located((By.ID, "msisdn_input_value")))
        dn_input.send_keys(data['DN'])
        dn_input.send_keys(Keys.TAB)
        time.sleep(3)

        # Validación de Éxito vs Error Pop-up
        try:
            WebDriverWait(self.driver, 7).until(
                EC.presence_of_element_located((By.XPATH, "//select[@id='Donor_input_select']/option[position()>1]"))
            )
        except:
            self.driver.switch_to.default_content() # Buscar pop-up fuera
            try:
                error_msg = self.driver.find_element(By.XPATH, "//div[contains(@class, 'popwin_error')]").text
                return "GESTIONADA", error_msg
            except:
                raise Exception("Fallo en validación de DN")

        # Llenado de Datos
        nip = utils.format_nip(data['NIP'])
        self.driver.find_element(By.ID, "pinpassword_input_value").send_keys(nip)
        self.driver.find_element(By.ID, "pinconfirm_input_value").send_keys(nip)
        Select(self.driver.find_element(By.NAME, "portInCurrentRatingCategory")).select_by_value("0")
        self.driver.find_element(By.ID, "nextBtn").click()
        
        # SALTO AL IFRAME #14 (Modal Register)
        self.driver.switch_to.default_content()
        iframes = wait.until(EC.presence_of_all_elements_located((By.TAG_NAME, "iframe")))
        self.driver.switch_to.frame(iframes[14])
        wait.until(EC.element_to_be_clickable((By.XPATH, "//span[contains(., 'Register')]"))).click()
        
        # REGRESO AL IFRAME #13
        self.driver.switch_to.default_content()
        iframes = wait.until(EC.presence_of_all_elements_located((By.TAG_NAME, "iframe")))
        self.driver.switch_to.frame(iframes[13])
        
        # Formulario Final del Cliente
        curp = str(data['VALIDACIÓN DE CURP']).strip()
        self.driver.find_element(By.NAME, "#BMEAttr.paramCustBaseInfo.custBriefInfo.idNumber").send_keys(curp)
        self.driver.find_element(By.NAME, "#BMEAttr.paramCustBaseInfo.custExtPerson.extAttrs.custRfc").send_keys(utils.generar_rfc(curp))
        self.driver.find_element(By.NAME, "#BMEAttr.paramCustBaseInfo.custBriefInfo.name1").send_keys(data['Nombre(s)'])
        self.driver.find_element(By.NAME, "#BMEAttr.paramCustBaseInfo.custExtPerson.birthday").send_keys(utils.format_fecha(data['Fecha Nacimiento']))
        self.driver.find_element(By.ID, "saveBtn").click()

        # Flujo de Carrito (Simplificado)
        time.sleep(5)
        self.driver.switch_to.default_content() # Asegurar contexto para el diálogo final
        # ... (Aquí sigue tu lógica de clics en paynow, etc.) ...
        
        return self._ejecutar_bucle_confirmacion(curp)

    def _ejecutar_bucle_confirmacion(self, curp):
        """Implementa la lógica de reintentos (hasta 25 veces) para el cierre final."""
        intentos = 0
        while intentos < 25:
            intentos += 1
            try:
                # Regresar al contexto del formulario final (Iframe 13)
                iframes = self.driver.find_elements(By.TAG_NAME, "iframe")
                self.driver.switch_to.frame(iframes[13])
                
                input_f = WebDriverWait(self.driver, 10).until(EC.visibility_of_element_located((By.ID, "curp_input_value")))
                input_f.clear()
                input_f.send_keys(curp)
                input_f.send_keys(Keys.TAB)
                
                self.js_click("Save")
                time.sleep(1)
                self.js_click("Submit")
                
                # Verificar éxito
                self.driver.switch_to.default_content()
                WebDriverWait(self.driver, 5).until(EC.visibility_of_element_located((By.XPATH, "//div[contains(text(), 'window will be closed')]")))
                return "OK", "Éxito total"
            except:
                self.driver.switch_to.default_content()
                try: # Si hay pop-up de error, cerrarlo y reintentar
                    self.driver.find_element(By.XPATH, "//span[text()='OK']").click()
                except: pass
        return "ERROR", "Límite de reintentos excedido"