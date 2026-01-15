import random

def generar_domino():
    mazo = [(i, j) for i in range(7) for j in range(i, 7)]
    random.shuffle(mazo)
    return mazo

class Jugador:
    def __init__(self, username: str, mano : list[tuple[int, int]]):
        self.username = username
        self.mano: list[tuple[int, int]] = mano

    def elegir_jugada(self, estado_juego):
        # intenta jugar cualquier ficha válida
        for ficha in self.mano:
            if estado_juego.es_jugada_valida(ficha):
                return ("jugar", ficha)

        if estado_juego.mazo:
            return ("robar", None)

        return ("pasar", None)
    
class Estado:
    def __init__(self):
        self.mazo : list[tuple[int, int]] = generar_domino()
        self.jugadores : dict[str, Jugador] = dict()
        self.juego : list[tuple[int, int]] = []
        self.turno : str = ""
    
    def robar_7(self): 
        mano = [] 
        for _ in range(7): 
            if self.mazo:
                mano.append(self.mazo.pop()) 
        return mano
    
    # pasa turno al siguiente jugador 
    def gestionar_turno(self): 
        if not self.turno: 
            self.turno = list(self.jugadores.keys())[0]
        else: 
            jugadores_ids = list(self.jugadores.keys()) 
            indice_actual = jugadores_ids.index(self.turno) 
            self.turno = jugadores_ids[(indice_actual + 1) % len(jugadores_ids)]
    
    def iniciar_juego(self, lista_id_jugadores: list[str]): 
        for id_jugador in lista_id_jugadores: 
            print(id_jugador)
            self.jugadores[id_jugador] = Jugador(id_jugador, self.robar_7())
        self.gestionar_turno()
        print(f"turno {self.turno}")
    
    def es_jugada_valida(self, ficha):
        if not self.juego:
            return True

        izquierda = self.juego[0][0]
        derecha = self.juego[-1][1]

        return (
            ficha[0] == izquierda or ficha[1] == izquierda or
            ficha[0] == derecha or ficha[1] == derecha
        )
    
    def ejecutar_turno(self):
        jugador = self.jugadores[self.turno]
        accion, ficha = jugador.elegir_jugada(self)

        if accion == "jugar":
            self.jugar_ficha(self.turno, ficha)

        elif accion == "robar":
            if self.mazo:
                jugador.mano.append(self.mazo.pop())

        elif accion == "pasar":
            pass

        return self.verificar_fin(self.turno)
    
    def jugar_ficha(self, jugador_id, ficha):
        jugador = self.jugadores[jugador_id]

        if not self.es_jugada_valida(ficha):
            return False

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
            else:
                self.juego.append((ficha[1], ficha[0]))

        jugador.mano.remove(ficha)
        return True

    def verificar_fin(self, jugador_id):
        self.gestionar_turno()
        if not self.jugadores[jugador_id].mano:
            return "ganó", jugador_id

        # bloqueo
        if all(
            not self.es_jugada_valida(f)
            for j in self.jugadores.values()
            for f in j.mano
        ) and not self.mazo:
            return "bloqueado", jugador_id

        return "continua", None
    
estado_juego = Estado()
estado_juego.iniciar_juego(["player1", "player2"])

count = 0

while True:
    # hacer jugada con jugador en turno
    resultado, jugador = estado_juego.ejecutar_turno()
    print(resultado)
    count += 1
    if resultado == "ganó":
        print(f"Gano el jugador {jugador} en el turno {count}")
        break
    elif resultado == "bloqueado":
        # contar quien tiene menos puntos
        for jugador in estado_juego.jugadores.keys():
            print(f"Jugador {jugador} tiene {sum(map(sum, estado_juego.jugadores[jugador].mano))}")
        break