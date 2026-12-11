# Get subgrid dimensions--------------------------
def get_box_size(size):
    sizes = {
        4: (2, 2),
        6: (2, 3),
        9: (3, 3)
    }

    if size not in sizes:
        raise ValueError("Unsupported Sudoku size")

    return sizes[size]


# Copy the board----------------------
def copy_board(board):
    return [row.copy() for row in board]


# Check row--------------------------------
def check_row(board, row, number):
    return number not in board[row]


# Check column---------------------------
def check_column(board, col, number):

    for row in board:
        if row[col] == number:
            return False

    return True


# Check subgrid----------------------------
def check_box(board, row, col, number):

    height, width = get_box_size(len(board))

    start_row = (row // height) * height
    start_col = (col // width) * width

    for r in range(start_row, start_row + height):
        for c in range(start_col, start_col + width):

            if board[r][c] == number:
                return False

    return True


# Check whether a move is valid-------------------------
def is_valid_move(board, row, col, number):

    size = len(board)

    if not (0 <= row < size and 0 <= col < size):
        return False

    if type(number) is not int or not 1 <= number <= size:
        return False

    if board[row][col] != 0:
        return False

    return (
        check_row(board, row, number)
        and check_column(board, col, number)
        and check_box(board, row, col, number)
    )


# Find the first empty cell-------------------------
def find_empty_cell(board):

    for r in range(len(board)):
        for c in range(len(board)):

            if board[r][c] == 0:
                return r, c

    return None


# Count duplicate numbers--------------------------------
def _duplicate_count(values):

    filled = [value for value in values if value != 0]

    return len(filled) - len(set(filled))


# Count all Sudoku conflicts----------------------------------
def count_conflicts(board):

    size = len(board)
    height, width = get_box_size(size)

    conflicts = 0

    # Row conflicts
    for row in board:
        conflicts += _duplicate_count(row)

    # Column conflicts
    for c in range(size):

        column = [
            board[r][c] for r in range(size)
        ]

        conflicts += _duplicate_count(column)

    # Subgrid conflicts
    for r in range(0, size, height):
        for c in range(0, size, width):

            box = []

            for i in range(r, r + height):
                for j in range(c, c + width):

                    box.append(board[i][j])

            conflicts += _duplicate_count(box)

    return conflicts


# Validate the original Sudoku board--------------------------
def validate_board(board):

    if not isinstance(board, list):
        return False

    size = len(board)

    if size not in (4, 6, 9):
        return False

    for row in board:

        if not isinstance(row, list):
            return False

        if len(row) != size:
            return False

        for number in row:

            if type(number) is not int:
                return False

            if not 0 <= number <= size:
                return False

    return count_conflicts(board) == 0


# Check whether the Sudoku is solved---------------------------
def is_solved(board, puzzle=None):

    if not validate_board(board):
        return False

    if find_empty_cell(board) is not None:
        return False

    if puzzle is not None:

        if not validate_board(puzzle):
            return False

        if len(board) != len(puzzle):
            return False

        for r in range(len(puzzle)):
            for c in range(len(puzzle)):

                if puzzle[r][c] != 0:

                    if board[r][c] != puzzle[r][c]:
                        return False

    return True
