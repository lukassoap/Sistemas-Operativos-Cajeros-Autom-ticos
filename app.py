from flask import Flask, render_template, request, jsonify
import threading
import importlib.util

app = Flask(__name__)


def importar_modulo(nombre, ruta):
    spec = importlib.util.spec_from_file_location(nombre, ruta)
    modulo = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(modulo)
    return modulo

mod_basico = importar_modulo("tipo_basico", "Tipo Basico.py")
mod_complejo = importar_modulo("tipo_complejo", "Tipo Complejos.py")

CuentaBasica = mod_basico.CuentaBasica
CuentaCompleja = mod_complejo.CuentaCompleja

def correr_simulacion(version, saldo_inicial, num_hilos, monto, op_mode):
    res_type, lock_mode = version.split("-")
    usar_lock = (lock_mode == "safe")

    if res_type == "basic":
        cuenta = CuentaBasica(saldo_inicial)
    else:
        cuenta = CuentaCompleja("CTA-999" if usar_lock else "CTA-123", saldo_inicial)

    saldo_esperado = saldo_inicial
    ops_lista = []
    for i in range(num_hilos):
        op = "deposit" if op_mode == "deposit" else ("withdraw" if op_mode == "withdraw" else ("withdraw" if i % 2 == 0 else "deposit"))
        ops_lista.append(op)
        if op == "withdraw":
            if saldo_esperado >= monto:
                saldo_esperado -= monto
        else:
            saldo_esperado += monto

    hilos = []
    for i, op in enumerate(ops_lista):
        if op == "withdraw":
            metodo = cuenta.retirar_seguro if usar_lock else cuenta.retirar_normal
        else:
            metodo = cuenta.depositar_seguro if usar_lock else cuenta.depositar_normal
            
        t = threading.Thread(target=metodo, args=(f"Thread-{i+1} · Cajero {i+1}", monto))
        hilos.append(t)
        t.start()

    for t in hilos:
        t.join()

    final_balance = cuenta.saldo if res_type == "basic" else cuenta.datos["saldo"]
    historial = [] if res_type == "basic" else cuenta.datos["historial"]
    race_detected = (final_balance != saldo_esperado)

    if race_detected:
        for item in cuenta.traza:
            if item["resultStatus"] == "success":
                item["resultStatus"] = "error"
                item["resultLabel"] = "[Falla] Carrera"

    return {
        "finalBalance": final_balance,
        "expectedBalance": saldo_esperado,
        "raceDetected": race_detected,
        "historial": historial,
        "logs": cuenta.traza
    }

@app.route("/")
def index():
    return render_template("index.html")

@app.route("/simular", methods=["POST"])
def simular():
    data = request.json
    res = correr_simulacion(
        data.get("version", "complex-safe"),
        int(data.get("balance", 100)),
        int(data.get("threads", 2)),
        int(data.get("amount", 100)),
        data.get("opMode", "withdraw")
    )
    return jsonify(res)

@app.route("/comparar", methods=["POST"])
def comparar():
    data = request.json
    saldo = int(data.get("balance", 100))
    hilos = int(data.get("threads", 2))
    monto = int(data.get("amount", 100))
    op_mode = data.get("opMode", "withdraw")
    
    resultados = {}
    for v in ["basic-unsafe", "basic-safe", "complex-unsafe", "complex-safe"]:
        resultados[v] = correr_simulacion(v, saldo, hilos, monto, op_mode)
    return jsonify(resultados)

if __name__ == "__main__":
    app.run(debug=True)