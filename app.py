from flask import Flask, jsonify, request
import random

app = Flask(__name__)

# Generar fichas de dominó (doble-6)
def generar_domino():
    return [(i, j) for i in range(7) for j in range(i, 7)]

class Estado:
    def __init__(self):
        self.mazo : list[tuple[int, int]] = generar_domino()
        self.jugadores : dict[str, list[tuple[int, int]]] = {}
        # marcar ambos lados
        self.juego : list[tuple[int, int]] = []
        self.turno : str = ""
    
    def robar_7(self, mazo):
        mano = []
        for _ in range(7):
            if mazo:
                mano.append(mazo.pop())
        return mano
    
    def iniciar_juego(self, lista_id_jugadores: list[str]):
        for id_jugador in lista_id_jugadores:
            self.jugadores[id_jugador] = self.robar_7(self.mazo)
            self.turno = lista_id_jugadores[0]
    
    def jugar_ficha(self, jugador_id: str, ficha: tuple[int, int]):
        if jugador_id in self.jugadores and ficha in self.jugadores[jugador_id]:
            if not self.juego:
                self.juego.append(ficha)
            else:
                izquierda = self.juego[0][0]
                derecha = self.juego[-1][1]

                if ficha[1] == izquierda:
                    self.juego.insert(0, ficha)
                elif ficha[0] == izquierda:
                    self.juego.insert(0, (ficha[1], ficha[0]))
                elif ficha[0] == derecha:
                    self.juego.append(ficha)
                elif ficha[1] == derecha:
                    self.juego.append((ficha[1], ficha[0]))
                else:
                    return False
        self.jugadores[jugador_id].remove(ficha)
        self.gestionar_turno()
        return True

    def gestionar_turno(self):
        if not self.turno:
            self.turno = list(self.jugadores.keys())[0]
        else:
            jugadores_ids = list(self.jugadores.keys())
            indice_actual = jugadores_ids.index(self.turno)
            self.turno = jugadores_ids[(indice_actual + 1) % len(jugadores_ids)]

estado_juego = Estado()

@app.route("/")
def index():
    return app.send_static_file("index.html")

@app.route("/init", methods=["GET"])
def iniciar_juego():
    estado_juego.mazo = generar_domino()
    random.shuffle(estado_juego.mazo)
    estado_juego.jugadores = {}
    estado_juego.juego = []

    estado_juego.iniciar_juego(["jugador1", "jugador2"])

    return jsonify({
        "mazo": estado_juego.mazo,
        "jugadores": estado_juego.jugadores,
        "juego": estado_juego.juego,
        "turno": estado_juego.turno
    })

@app.route("/robar", methods=["POST"])
def robar_ficha():
    
    data = request.get_json()
    
    jugador_id = data.get("jugador_id")
    estado_juego.gestionar_turno()
    
    if estado_juego.mazo:
        ficha = estado_juego.mazo.pop()
        estado_juego.jugadores[jugador_id].append(ficha)
        return jsonify({"mazo": estado_juego.mazo, "jugadores": estado_juego.jugadores, "juego": estado_juego.juego, "turno": estado_juego.turno})

    return jsonify({"error": "No hay más fichas"}), 400

@app.route("/jugar", methods=["POST"])
def jugar_turno():
    data = request.get_json()
    jugador_id = data.get("jugador_id")
    ficha = data.get("ficha")

    if estado_juego.jugar_ficha(jugador_id, tuple(ficha)):
        return jsonify({"mazo": estado_juego.mazo, "jugadores": estado_juego.jugadores, "juego": estado_juego.juego, "turno": estado_juego.turno})
    elif len(estado_juego.jugadores.get(jugador_id, [])) == 0:
        return jsonify({"mazo": estado_juego.mazo, "jugadores": estado_juego.jugadores, "juego": estado_juego.juego, "turno": estado_juego.turno})
    return jsonify({"error": "Ficha no válida o jugador no encontrado"}), 400

if __name__ == "__main__":
    app.run(debug=True)
