import threading
import time

class CuentaCompleja:
    def __init__(self, id_cuenta, saldo_inicial):
        # Representación del recurso un poco más realista con un diccionario
        self.datos = {
            "id": id_cuenta,
            "saldo": int(saldo_inicial),
            "estado": "activa",
            "historial": []
        }
        self.lock = threading.Lock()
        self.traza = []

    def _formato_estado(self):
        return f'{{"id": "{self.datos["id"]}", "saldo": {self.datos["saldo"]}, "historial": [{len(self.datos["historial"])}]}}'

    def retirar_normal(self, cajero, monto):
        antes = self._formato_estado()
        # --- Sección crítica expuesta ---
        if self.datos["estado"] == "activa" and self.datos["saldo"] >= monto:
            time.sleep(0.1)
            self.datos["saldo"] -= monto
            self.datos["historial"].append(f"{cajero} sacó ${monto}")
            print(f"[Error] {cajero} procesado. Saldo actual: ${self.datos['saldo']}")
            estado_res, etiqueta = "success", "[Falla] Sin candado"
        else:
            print(f"[Error] {cajero} rechazado.")
            estado_res, etiqueta = "warning", "[Falla] Sin fondos"
        # --------------------------------

        self.traza.append({
            "thread": cajero,
            "operation": f"Retiro ${monto:.2f}",
            "before": antes,
            "resultStatus": estado_res,
            "resultLabel": etiqueta,
            "after": self._formato_estado()
        })

    def retirar_seguro(self, cajero, monto):
        with self.lock:
            antes = self._formato_estado()
            # --- Sección crítica segura ---
            if self.datos["estado"] == "activa" and self.datos["saldo"] >= monto:
                time.sleep(0.1)
                self.datos["saldo"] -= monto
                self.datos["historial"].append(f"{cajero} sacó ${monto}")
                print(f"[Ok] {cajero} procesado. Saldo actual: ${self.datos['saldo']}")
                estado_res, etiqueta = "success", "[Ok] Procesado"
            else:
                print(f"[Ok] {cajero} rechazado.")
                estado_res, etiqueta = "warning", "[Ok] Sin fondos"
            # ------------------------------

            self.traza.append({
                "thread": cajero,
                "operation": f"Retiro ${monto:.2f}",
                "before": antes,
                "resultStatus": estado_res,
                "resultLabel": etiqueta,
                "after": self._formato_estado()
            })

    def depositar_normal(self, cajero, monto):
        antes = self._formato_estado()
        temp = self.datos["saldo"]
        time.sleep(0.1)
        self.datos["saldo"] = temp + monto
        self.datos["historial"].append(f"{cajero} depositó ${monto}")
        self.traza.append({
            "thread": cajero, "operation": f"Depósito ${monto:.2f}",
            "before": antes, "resultStatus": "success", "resultLabel": "[Falla] Sin candado",
            "after": self._formato_estado()
        })

    def depositar_seguro(self, cajero, monto):
        with self.lock:
            antes = self._formato_estado()
            temp = self.datos["saldo"]
            time.sleep(0.1)
            self.datos["saldo"] = temp + monto
            self.datos["historial"].append(f"{cajero} depositó ${monto}")
            self.traza.append({
                "thread": cajero, "operation": f"Depósito ${monto:.2f}",
                "before": antes, "resultStatus": "success", "resultLabel": "[Ok] Depósito",
                "after": self._formato_estado()
            })

if __name__ == "__main__":
    print("--- PRUEBA COMPLEJA 1: SIN SINCRONIZAR ---")
    cuenta = CuentaCompleja("CTA-123", 100)
    hilos = [threading.Thread(target=cuenta.retirar_normal, args=(f"Cajero {i+1}", 100)) for i in range(2)]
    for h in hilos: h.start()
    for h in hilos: h.join()
    print(f"Saldo final: ${cuenta.datos['saldo']} | Historial: {cuenta.datos['historial']}\n")

    print("--- PRUEBA COMPLEJA 2: CON MUTEX ---")
    cuenta2 = CuentaCompleja("CTA-999", 100)
    hilos2 = [threading.Thread(target=cuenta2.retirar_seguro, args=(f"Cajero {i+1}", 100)) for i in range(2)]
    for h in hilos2: h.start()
    for h in hilos2: h.join()
    print(f"Saldo final: ${cuenta2.datos['saldo']} | Historial: {cuenta2.datos['historial']}")