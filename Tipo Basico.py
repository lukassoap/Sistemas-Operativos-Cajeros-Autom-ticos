import threading
import time

class CuentaBasica:
    def __init__(self, saldo_inicial):
        # El recurso compartido en su versión más simple (un entero)
        self.saldo = int(saldo_inicial)
        # Candado para cuando queramos sincronizar
        self.lock = threading.Lock()
        # Lista para enviar la ejecución a la interfaz web
        self.traza = []

    def retirar_normal(self, cajero, monto):
        # Escenario sin sincronizar para comprobar que falla
        antes = f"saldo: ${self.saldo:.2f}"
        
        # --- Inicio de la sección crítica ---
        if self.saldo >= monto:
            time.sleep(0.1)  # Simulamos el tiempo que tarda la red
            self.saldo -= monto
            print(f"[Falla] {cajero} sacó ${monto}. Quedan: ${self.saldo}")
            estado_res, etiqueta = "success", "[Falla] Sin candado"
        else:
            print(f"[Falla] {cajero} rebotado por fondos.")
            estado_res, etiqueta = "warning", "[Falla] Sin fondos"
        # --- Fin de la sección crítica ---

        self.traza.append({
            "thread": cajero,
            "operation": f"Retiro ${monto:.2f}",
            "before": antes,
            "resultStatus": estado_res,
            "resultLabel": etiqueta,
            "after": f"saldo: ${self.saldo:.2f}"
        })

    def retirar_seguro(self, cajero, monto):
        # Bloqueamos el acceso para los demás hilos
        self.lock.acquire()
        try:
            antes = f"saldo: ${self.saldo:.2f}"
            # --- Inicio de la sección crítica protegida ---
            if self.saldo >= monto:
                time.sleep(0.1) 
                self.saldo -= monto
                print(f"[Seguro] {cajero} sacó ${monto}. Quedan: ${self.saldo}")
                estado_res, etiqueta = "success", "[Ok] Procesado"
            else:
                print(f"[Seguro] {cajero} rebotado por fondos.")
                estado_res, etiqueta = "warning", "[Ok] Sin fondos"
            # --- Fin de la sección crítica protegida ---

            self.traza.append({
                "thread": cajero,
                "operation": f"Retiro ${monto:.2f}",
                "before": antes,
                "resultStatus": estado_res,
                "resultLabel": etiqueta,
                "after": f"saldo: ${self.saldo:.2f}"
            })
        finally:
            # Soltamos el candado al terminar
            self.lock.release()

    def depositar_normal(self, cajero, monto):
        antes = f"saldo: ${self.saldo:.2f}"
        temp = self.saldo
        time.sleep(0.1)
        self.saldo = temp + monto
        self.traza.append({
            "thread": cajero, "operation": f"Depósito ${monto:.2f}",
            "before": antes, "resultStatus": "success", "resultLabel": "[Falla] Sin candado",
            "after": f"saldo: ${self.saldo:.2f}"
        })

    def depositar_seguro(self, cajero, monto):
        with self.lock:
            antes = f"saldo: ${self.saldo:.2f}"
            temp = self.saldo
            time.sleep(0.1)
            self.saldo = temp + monto
            self.traza.append({
                "thread": cajero, "operation": f"Depósito ${monto:.2f}",
                "before": antes, "resultStatus": "success", "resultLabel": "[Ok] Depósito",
                "after": f"saldo: ${self.saldo:.2f}"
            })

if __name__ == "__main__":
    print("--- PRUEBA 1: SIN SINCRONIZAR ---")
    cuenta = CuentaBasica(100)
    hilos = [threading.Thread(target=cuenta.retirar_normal, args=(f"Cajero {i+1}", 100)) for i in range(2)]
    for h in hilos: h.start()
    for h in hilos: h.join()
    print(f"Saldo arruinado: ${cuenta.saldo}\n")

    print("--- PRUEBA 2: CON MUTEX ---")
    cuenta2 = CuentaBasica(100)
    hilos2 = [threading.Thread(target=cuenta2.retirar_seguro, args=(f"Cajero {i+1}", 100)) for i in range(2)]
    for h in hilos2: h.start()
    for h in hilos2: h.join()
    print(f"Saldo correcto: ${cuenta2.saldo}")