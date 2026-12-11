import random

from helpers import copy_board
from helpers import validate_board
from helpers import is_solved

from genetic_algorithm import (
    POPULATION_SIZE,
    MAX_GENERATIONS,
    ELITE_COUNT,
    initialize_population,
    fitness,
    tournament_selection,
    crossover,
    mutate
)

LOCAL_SEARCH_STEPS = 5

def local_search(offspring, puzzle):
    board = copy_board(offspring)
    current_fitness = fitness(board)
    size = len(puzzle)

    valid_rows = []

    for row in range(size):
        empty_cells = [
            col for col in range(size)
            if puzzle[row][col] == 0
        ]

        if len(empty_cells) >= 2:
            valid_rows.append(row)

    if not valid_rows:
        return board

    for _ in range(LOCAL_SEARCH_STEPS):
        if current_fitness == 0:
            break

        row = random.choice(valid_rows)

        empty_cells = [
            col for col in range(size)
            if puzzle[row][col] == 0
        ]

        col1, col2 = random.sample(empty_cells, 2)

        candidate = copy_board(board)

        candidate[row][col1], candidate[row][col2] = (
            candidate[row][col2],
            candidate[row][col1]
        )

        new_fitness = fitness(candidate)

        if new_fitness < current_fitness:
            board = candidate
            current_fitness = new_fitness

    return board

def memetic_algorithm(puzzle):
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
            offspring = local_search(offspring, puzzle)
            next_generation.append(offspring)

        population = next_generation

    return best_board, generation, best_fitness