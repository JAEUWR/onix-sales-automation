import random
import string

class OnixUtils:
    @staticmethod
    def format_nip(nip):
        """Asegura NIP de 4 dígitos."""
        return str(nip).strip().zfill(4)

    @staticmethod
    def format_fecha(fecha):
        """Asegura formato DD/MM/AAAA."""
        try:
            partes = str(fecha).strip().split('/')
            if len(partes) == 3:
                return f"{partes[0].zfill(2)}/{partes[1].zfill(2)}/{partes[2]}"
            return fecha
        except:
            return fecha

    @staticmethod
    def generar_rfc(curp):
        """Genera RFC sintético basado en CURP."""
        if len(str(curp)) >= 10:
            base_rfc = str(curp)[:10].upper()
            letras = ''.join(random.choices(string.ascii_uppercase, k=2))
            numero = str(random.randint(1, 9))
            return base_rfc + letras + numero
        return "XAXX010101000"