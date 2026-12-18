from search import * 
import random


class NQueensLocalSearchProblem(Problem):
    """The problem of placing N queens on an NxN board with none attacking
    each other. A state is represented as an N-element array, where
    a value of r in the c-th entry means there is a queen at column c,
    row r, and a value of -1 means that the c-th column has not been
    filled in yet. We fill in columns left to right.
    >>> depth_first_tree_search(NQueensProblem(8))
    <Node (7, 3, 0, 2, 5, 1, 6, 4)>
    """

    def __init__(self, N):
        super().__init__(tuple([-1] * N))
        self.num_evaluations = 0
        self.initial = tuple(random.randrange(N) for _ in range(N))
        self.N = N

    def actions(self, state):
        """In the leftmost empty column, try all non-conflicting rows."""
        result = []
        for col in range(self.N):
            for row in range(self.N):
                if row != state[col]:
                    result.append((col, row))
        return tuple(result)


    def result(self, state, mov):
        """Place the next queen at the given row."""
        col, row = mov
        new = list(state)
        new[col] = row
        return tuple(new)

    def conflicted(self, state, row, col):
        """Would placing a queen at (row, col) conflict with anything?"""
        return any(self.conflict(row, col, state[c], c)
                   for c in range(col))

    def conflict(self, row1, col1, row2, col2):
        """Would putting two queens in (row1, col1) and (row2, col2) conflict?"""
        return (row1 == row2 or  # same row
                col1 == col2 or  # same column
                row1 - col1 == row2 - col2 or  # same \ diagonal
                row1 + col1 == row2 + col2)  # same / diagonal

    def goal_test(self, state):
        """Check if all columns filled, no conflicts."""
        if state[-1] == -1:
            return False
        return not any(self.conflicted(state, state[col], col)
                       for col in range(len(state)))

    def h(self, node):
        """Return number of conflicting queens for a given node"""
        num_conflicts = 0
        for (c1, r1) in enumerate(node.state):
            for (c2, r2) in enumerate(node.state):
                if (r1, c1) != (r2, c2):
                    num_conflicts += self.conflict(r1, c1, r2, c2)

        return num_conflicts
    
    def value(self, state):
        self.num_evaluations += 1
        return -(self.h(Node(state)) // 2)

    def imprimir_tablero(self, state):
        """Imprime el tablero con casillas blancas/negras y reinas.
        state[col] = fila de la reina de esa columna."""
        for row in range(self.N):
            linea = ""
            for col in range(self.N):
                if state[col] == row:
                    linea += "👑"
                elif (row + col) % 2 == 0:
                    linea += "⬜"
                else:
                    linea += "⬛"
            print(linea)
        print()



def test_hill_climbing():
    problem = NQueensLocalSearchProblem(8)
    result = hill_climbing_node(problem)
    if problem.goal_test(result.state):
        print("Hill Climbing encontró una solución válida:", result.state)
    else:
        print("Hill Climbing no encontró una solución válida:", result.state)
    problem.imprimir_tablero(result.state)

#test_hill_climbing()

def test_simulated_annealing():
    problem = NQueensLocalSearchProblem(8)
    result = simulated_annealing_node(problem, schedule=exp_schedule(k=20, lam=0.005, limit=1000))
    if problem.goal_test(result.state):
        print("Simulated annealing encontró una solución válida:", result)
    else:
        print("Simulated annealing no encontró una solución válida:", result)
    problem.imprimir_tablero(result.state)



def test_genetic_algorithm():
    problem = NQueensLocalSearchProblem(8)
    max_conflicts = problem.N * (problem.N - 1) // 2
    fitness_fn = lambda state: max_conflicts + problem.value(state)
    gene_pool = list(range(problem.N))

    pop = init_population(20, gene_pool, problem.N)
    result = genetic_algorithm(pop, fitness_fn, gene_pool=gene_pool,
                               f_thres=max_conflicts, ngen=10000, pmut=0.17)
    problem.imprimir_tablero(result)
    if problem.goal_test(result):
        print("Algoritmo Genético encontró una solución válida:", result)
    else:
        print("Algoritmo Genético no encontró una solución válida:", result)

#test_genetic_algorithm()


def nQueensHillClimbingSearch_Statistics(numExperimentos):
    aciertos = 0
    fallos = 0
    pasos_aciertos = 0
    pasos_fallos = 0
    total_evaluaciones = 0
    for i in range(numExperimentos):
        problem = NQueensLocalSearchProblem(8)
        result = hill_climbing_node(problem)
        total_evaluaciones += problem.num_evaluations
        if problem.goal_test(result.state):
            aciertos += 1
            pasos_aciertos += result.path_cost
        else:
            fallos += 1
            pasos_fallos += result.path_cost

    print(f"===EXPERIMENTO 1. nQueens Hill Climbing. Coste medio de pasos en {numExperimentos} experimentos ===")
    print("Resultados de la búsqueda de 8 reinas con Hill Climbing:")
    print(f"Éxitos: {aciertos}")
    print(f"Fallos: {fallos}")
    print(f"Porcentaje de éxito: {aciertos / numExperimentos * 100:.2f}%")
    print(f"Media de pasos en éxitos: {pasos_aciertos / aciertos:.2f}")
    print(f"Porcentaje de fallos: {fallos / numExperimentos * 100:.2f}%")
    print(f"Media de pasos en fallos: {pasos_fallos / fallos:.2f}")
    print(f"Media de pasos: {pasos_aciertos / aciertos + (fallos / aciertos) * (pasos_fallos / fallos):.2f}")
    print(f"Evaluaciones promedio: {total_evaluaciones / numExperimentos:.4f}")

nQueensHillClimbingSearch_Statistics(10000)


def random_restart_hill_climbing(N=8, max_restarts=1000):
    intentos = 0
    encontrado = False
    pasos = 0
    total_evaluaciones = 0
    for i in range(max_restarts):
        intentos += 1
        problem = NQueensLocalSearchProblem(8)
        result = hill_climbing_node(problem)
        total_evaluaciones += problem.num_evaluations
        if problem.goal_test(result.state):
            encontrado = True
            pasos += result.path_cost
            break
        else:
            pasos += result.path_cost

    if not encontrado:
        print("No se ha encontrado solución")
    else:
        return tuple((intentos, pasos , total_evaluaciones, result))

print()
print()
print()

intentos, pasos , total_evaluaciones, result = random_restart_hill_climbing()
print(f"===EXPERIMENTO 2. Random Restart Hill CLimbing.1 ejecución ===")
print("===Resultado de Random-Restart Hill Climbing ===")
print("Solución encontarda:", result.state)
print("Numero de intentos: ", intentos)
print("Numero total de pasos (fallos + aciertos): ", pasos)


print()
print()
print()


def statistics_random_restart(nExperimentos = 1000):
    pasos_t = 0
    intentos_t = 0
    evaluaciones_t = 0
    pasos_parcial = 0
    intentos_parcial = 0
    evaluaciones_parcial = 0

    for i in range(nExperimentos):
        res = random_restart_hill_climbing()
        intentos_parcial,pasos_parcial,evaluaciones_parcial, _= res
        pasos_t += pasos_parcial
        intentos_t += intentos_parcial
        evaluaciones_t += evaluaciones_parcial

    media_pasos = pasos_t / nExperimentos
    media_evaluaciones = evaluaciones_t / nExperimentos
    print(f"===EXPERIMENTO 3. Random Restart Hill CLimbing. Media de {nExperimentos} experimentos ===")
    print(f"Media de pasos: {media_pasos}")
    print(f"Media de Evaluaciones: {media_evaluaciones}. Este numero deberia de ser cercano a {(media_pasos + 7) * 58}")

statistics_random_restart()

print()
print()
print()

def nQueensSimuatedAnnealing_Statistics(numExperimentos = 1000):
    aciertos = 0
    fallos = 0
    pasos_aciertos = 0
    pasos_fallos = 0
    total_evaluaciones = 0
    for i in range(numExperimentos):
        problem = NQueensLocalSearchProblem(8)
        result = simulated_annealing_node(problem, schedule=exp_schedule(k=20, lam=0.005, limit=1000))
        total_evaluaciones += problem.num_evaluations
        if problem.goal_test(result.state):
            aciertos += 1
            pasos_aciertos += result.path_cost
        else:
            fallos += 1
            pasos_fallos += result.path_cost

    print(f"===EXPERIMENTO 4. nQueens Hill Climbing. Coste medio de pasos en {numExperimentos} experimentos ===")
    print("=== Estadísticas sobre 1000 ejecuciones ===")
    print(f"Porcentaje de éxito: {aciertos / numExperimentos * 100:.2f}%")
    print(f"Media de pasos en éxitos: {pasos_aciertos / aciertos:.2f}")
    print(f"Media de pasos en fallos: {pasos_fallos / fallos:.2f}")
    print(f"Media de pasos: {pasos_aciertos / aciertos + (fallos / aciertos) * (pasos_fallos / fallos):.2f}")
    print(f"Evaluaciones promedio: {total_evaluaciones / numExperimentos:.4f}")

nQueensSimuatedAnnealing_Statistics()
print()
print()
print()

def nQueensGeneticAlgorithm_1():
    problem = NQueensLocalSearchProblem(8)
    gene_pool = list(range(problem.N))
    max_conflicts = problem.N * (problem.N - 1) // 2
    fitness_fn = lambda state: max_conflicts + problem.value(state)
    population = init_population(20, gene_pool, problem.N)
    result = genetic_algorithm(population, fitness_fn, gene_pool=gene_pool,
                               f_thres=max_conflicts, ngen=10000, pmut=0.17)
    evaluaciones = problem.num_evaluations      
    exito = problem.goal_test(result)
    return problem, result, exito, evaluaciones


problema, resultado, exito, evaluaciones = nQueensGeneticAlgorithm_1()
conflictos = -problema.value(resultado)

print("===EXPERIMENTO 5. Genéticos 1 experimento ===")
print(f"Mejor individuo encontrado: {resultado}")
print(f"Conflictos del estado: {conflictos}")
print(f"Es solución (Is Goal): {exito}")
print(f"Algoritmo Genético: {evaluaciones} evaluaciones | Éxito: {exito}")

print()
print()
print()

def nQueensGeneticAlgorithm_Statistics(numExperimentos = 100):
    aciertos = 0
    total_evaluaciones = 0
    for i in range(numExperimentos):
        _,_,exito, evaluaciones = nQueensGeneticAlgorithm_1()
        total_evaluaciones += evaluaciones
        if exito:
            aciertos += 1

    print(f"===EXPERIMENTO 6. {numExperimentos} experimentos GENÉTICOS ===")
    print(f"Media de evaluaciones en {numExperimentos} experimentos: {total_evaluaciones / numExperimentos:.2f}")
    print(f"Porcentaje de éxitos en {numExperimentos} experimentos: {aciertos / numExperimentos * 100:.2f}%")

nQueensGeneticAlgorithm_Statistics()