import os
import time
import pandas as pd
import gspread
from dotenv import load_dotenv
from oauth2client.service_account import ServiceAccountCredentials
from onix_engine import OnixBot

load_dotenv()

def get_sheet():
    scope = ['https://spreadsheets.google.com/feeds', 'https://www.googleapis.com/auth/drive']
    creds = ServiceAccountCredentials.from_json_keyfile_name(os.getenv('GOOGLE_CREDS_PATH'), scope)
    client = gspread.authorize(creds)
    return client.open(os.getenv('SHEET_NAME')).worksheet(os.getenv('WORKSHEET_NAME'))

def main():
    while True:
        try:
            sheet = get_sheet()
            records = sheet.get_all_records()
            df = pd.DataFrame(records)
            
            # Buscar trámites donde INGRESO ONIX esté vacío y tengan datos completos
            pendientes = df[df['INGRESO ONIX'] == '']
            
            if not pendientes.empty:
                bot = OnixBot(
                    os.getenv('ONIX_URL'), os.getenv('ONIX_USER'), 
                    os.getenv('ONIX_PASS'), os.getenv('ONIX_DOMAIN')
                )
                bot.iniciar_browser()
                bot.login()
                
                for index, row in pendientes.iterrows():
                    # El índice real en Google Sheets es index + 2
                    row_idx = index + 2
                    bot.navegar_a_formulario()
                    status, msg = bot.procesar_registro(row)
                    
                    sheet.update_cell(row_idx, 13, status) # Columna INGRESO ONIX
                    print(f"DN {row['DN']} -> {status}: {msg}")
                
                bot.driver.quit()
            
            time.sleep(60)
        except Exception as e:
            print(f"Error en orquestador: {e}")
            time.sleep(30)

if __name__ == "__main__":
    main()