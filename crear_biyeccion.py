import random

def generar_domino():
    mazo = [(i, j) for i in range(7) for j in range(i, 7)]
    random.shuffle(mazo)
    return mazo

valores = []

for tupla in generar_domino():
    valores.append(sum(map(lambda x : x**2, tupla)))

if len(set(generar_domino())) == len(set(valores)):
    print("ahuevo")
else:
    print("ni pedo")