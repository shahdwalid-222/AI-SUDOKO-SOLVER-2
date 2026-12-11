import random
from helpers import copy_board
from helpers import count_conflicts
from helpers import validate_board
from helpers import is_solved

POPULATION_SIZE = 100
MAX_GENERATIONS = 500
CROSSOVER_RATE = 80
MUTATION_RATE = 10
TOURNAMENT_SIZE = 3
ELITE_COUNT = 2


def create_chromosome(puzzle):
    size = len(puzzle)
    board = copy_board(puzzle)

    for row in board:
        missing = [
            num for num in range(1, size + 1)
            if num not in row
        ]
        random.shuffle(missing)

        for col in range(size):
            if row[col] == 0:
                row[col] = missing.pop()

    return board


def initialize_population(puzzle):
    population = []

    for _ in range(POPULATION_SIZE):
        chromosome = create_chromosome(puzzle)
        population.append(chromosome)

    return population


def fitness(board):
    return count_conflicts(board)


def tournament_selection(population):
    tournament = random.sample(population, TOURNAMENT_SIZE)
    parent = min(tournament, key=fitness)
    return parent


def crossover(parent1, parent2):
    random_number = random.randint(0, 99)

    if random_number < CROSSOVER_RATE:
        size = len(parent1)
        point = random.randint(1, size - 1)
        offspring = parent1[:point] + parent2[point:]
    else:
        offspring = parent1

    return copy_board(offspring)


def mutate(offspring, puzzle):
    random_number = random.randint(0, 99)

    if random_number < MUTATION_RATE:
        size = len(puzzle)
        valid_rows = []

        for row in range(size):
            empty_cells = [
                col for col in range(size)
                if puzzle[row][col] == 0
            ]

            if len(empty_cells) >= 2:
                valid_rows.append(row)

        if valid_rows:
            row = random.choice(valid_rows)
            empty_cells = [
                col for col in range(size)
                if puzzle[row][col] == 0
            ]
            col1, col2 = random.sample(empty_cells, 2)

            offspring[row][col1], offspring[row][col2] = (
                offspring[row][col2],
                offspring[row][col1]
            )

    return offspring


def genetic_algorithm(puzzle):
    if not validate_board(puzzle):
        raise ValueError("Invalid Sudoku puzzle")

    population = initialize_population(puzzle)

    for generation in range(MAX_GENERATIONS + 1):
        population.sort(key=fitness)
        best_board = population[0]
        best_fitness = fitness(best_board)

        if best_fitness == 0 and is_solved(best_board, puzzle):
            return best_board, generation, best_fitness

        if generation == MAX_GENERATIONS:
            break

        next_generation = [
            copy_board(board)
            for board in population[:ELITE_COUNT]
        ]

        while len(next_generation) < POPULATION_SIZE:
            parent1 = tournament_selection(population)
            parent2 = tournament_selection(population)
            offspring = crossover(parent1, parent2)
            offspring = mutate(offspring, puzzle)
            next_generation.append(offspring)

        population = next_generation

    return best_board, generation, best_fitness