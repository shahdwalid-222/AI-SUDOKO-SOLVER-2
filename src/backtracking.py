from helpers import copy_board
from helpers import validate_board
from helpers import find_empty_cell
from helpers import is_valid_move
from helpers import is_solved


def backtracking_algorithm(puzzle):
    if not validate_board(puzzle):
        raise ValueError("Invalid Sudoku puzzle")

    board = copy_board(puzzle)
    size = len(board)
    iterations = 0
    backtracks = 0

    def solve():
        nonlocal iterations, backtracks

        empty = find_empty_cell(board)

        if empty is None:
            return is_solved(board, puzzle)

        row, col = empty

        for number in range(1, size + 1):
            iterations += 1

            if is_valid_move(board, row, col, number):
                board[row][col] = number

                if solve():
                    return True

                board[row][col] = 0
                backtracks += 1

        return False

    success = solve()

    if success:
        return board, iterations, backtracks

    return None, iterations, backtracks