from games import * 
import time
import search

def eval_conecta4_basica(state, player, game):
    filas, cols = game.h, game.v
    centro = (cols) / 2
    peso = lambda x: cols - abs(x - centro)

    h = 0
    for (x, y), ficha in state.board.items():
        if ficha == player:
            if x > centro - 1 and x < centro + 1:
                h -= 2
            else:
                h -= 1
        else:
            if x > centro - 1 and x < centro + 1:
                h += 2
            else:
                h += 1

    maximo = peso(centro) * cols * filas
    return 0.9 * h / maximo

def comparar_minimax_alfabeta(game, profundidades=range(1, 8)):
    state = game.initial
    player = game.to_move(state)

    # Adaptadores: cada búsqueda llama a la heurística con distinta firma
    f_eval = lambda s, p: eval_conecta4_basica(s, p, game)      # Minimax: (state, player)
    eval_fn = lambda s: eval_conecta4_basica(s, player, game)   # Alfa-Beta: (state)

    print("=" * 110)
    print("COMPARATIVA DE RENDIMIENTO: MINIMAX CUTOFF vs PODA ALFA-BETA CUTOFF")
    print("=" * 110)
    print(f"{'Profundidad (d)':>15} | {'MM Nodos':>9} | {'MM Tiempo (s)':>13} | "
          f"{'AB Nodos':>9} | {'AB Podas':>8} | {'AB Tiempo (s)':>13} | {'Ahorro Nodos (%)':>16}")
    print("-" * 110)

    for d in profundidades:
        t0 = time.perf_counter()
        mm_accion, mm_valor, mm_nodos = minimax_cutoff_search(state, game, f_eval, d)
        mm_tiempo = time.perf_counter() - t0

        t0 = time.perf_counter()
        ab_accion, ab_valor, ab_nodos, ab_podas = alpha_beta_cutoff_search_instrumented(
            state, game, d=d, eval_fn=eval_fn)
        ab_tiempo = time.perf_counter() - t0

        ahorro = (mm_nodos - ab_nodos) / mm_nodos * 100

        print(f"{d:>15} | {mm_nodos:>9} | {mm_tiempo:>13.4f} | "
              f"{ab_nodos:>9} | {ab_podas:>8} | {ab_tiempo:>13.4f} | {ahorro:>15.1f}%")
    print("=" * 110)


#game = ConnectFour(h=7, v=6, k=4)
#comparar_minimax_alfabeta(game)

def imprimir_tablero(state, game):
    """Dibuja el tablero. x = fila (1 arriba, game.h abajo), y = columna (1..game.v)."""
    ancho = 4 * game.v + 1
    print("=" * ancho)
    for x in range(1, game.h + 1):
        fila = [state.board.get((x, y), '.') for y in range(1, game.v + 1)]
        print("| " + " | ".join(fila) + " |")
    print("=" * ancho)
    print("  " + "   ".join(str(y) for y in range(1, game.v + 1)))



def jugar_conecta4():
    game = ConnectFour(h=7, v=6, k=4)
    humano, maquina = "X", "O"
    estado = game.initial
    eval_ia = lambda s: eval_conecta4_basica(s, maquina, game)
    print("Iniciando partida interactiva: Humano (X) vs IA Alfa-Beta d=4 (O)...") 
    imprimir_tablero(estado, game)
    while True:
        if game.to_move(estado) == humano:
            validas = sorted(a[1] for a in game.actions(estado))
            col = -1
            while(col not in validas):
                col = int(input(f"Turno de X. Elige columna {validas}: "))
            accion = next(a for a in game.actions(estado) if a[1] == col)
        else:
            print(f"Turno de IA ({maquina}) calculando a profundidad d={4}...")
            t0 = time.perf_counter()
            accion, _, nodos, podas = alpha_beta_cutoff_search_instrumented(
                estado, game, d=4, eval_fn=eval_ia)
            t = time.perf_counter() - t0
            print(f">> IA colocó ficha en la columna {accion[1]} "
                  f"(Nodos: {nodos}, Podas: {podas}, Tiempo: {t:.3f}s)")

        estado = game.result(estado, accion)   # registrar la jugada (humano o IA)
        imprimir_tablero(estado, game)
        if  game.terminal_test(estado):
            break

    resultado = game.utility(estado, humano)
    if resultado > 0:
        print("¡Has ganado!")
    elif resultado < 0:
        print("Gana la IA.")
    else:
        print("Empate.")

jugar_conecta4()

            
