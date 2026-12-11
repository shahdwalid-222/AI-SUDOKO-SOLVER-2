# Get subgrid dimensions--------------------------
def get_box_size(size):
    sizes = {
        4: (2, 2),                      # 4x4 grid -> 2 rows x 2 cols per subgrid
        6: (2, 3),                      # 6x6 grid -> 2 rows x 3 cols per subgrid
        9: (3, 3)                       # 9x9 grid -> 3 rows x 3 cols per subgrid
    }

    if size not in sizes:
        raise ValueError("Unsupported Sudoku size")  # Reject unsupported grid sizes like 5 or 7

    return sizes[size]                  # Return (height, width) tuple for the subgrid


# Copy the board----------------------
def copy_board(board):
    return [row.copy() for row in board]  # Create a new outer list and copy each row so edits don't mutate original rows


# Check row--------------------------------
def check_row(board, row, number):
    return number not in board[row]     # True if `number` is not already in that row


# Check column---------------------------
def check_column(board, col, number):

    for row in board:                   # Loop through every row in the board
        if row[col] == number:          # If `number` already appears in column `col`
            return False                # Invalid placement for this column

    return True                         # `number` is absent from column `col`


# Check subgrid----------------------------
def check_box(board, row, col, number):

    height, width = get_box_size(len(board))  # Get subgrid dimensions for the board size

    start_row = (row // height) * height      # Top row index of the subgrid containing (row, col)
    start_col = (col // width) * width        # Left col index of the subgrid containing (row, col)

    for r in range(start_row, start_row + height):      # Loop over rows inside this subgrid
        for c in range(start_col, start_col + width):  # Loop over columns inside this subgrid

            if board[r][c] == number:     # If `number` already exists inside this subgrid
                return False              # Invalid placement for this subgrid

    return True                           # `number` is not duplicated in this subgrid


# Check whether a move is valid-------------------------
def is_valid_move(board, row, col, number):

    size = len(board)                   # Grid dimension (4, 6, or 9)

    if not (0 <= row < size and 0 <= col < size):  # Check that (row, col) is inside board bounds
        return False

    if type(number) is not int or not 1 <= number <= size:  # Ensure `number` is a plain int (not bool) in 1..size
        return False

    if board[row][col] != 0:            # Only allow placing into an empty cell (0)
        return False

    return (
        check_row(board, row, number)         # Must not repeat in the row
        and check_column(board, col, number)  # Must not repeat in the column
        and check_box(board, row, col, number)  # Must not repeat in the subgrid
    )


# Find the first empty cell-------------------------
def find_empty_cell(board):

    for r in range(len(board)):         # Scan top to bottom by row
        for c in range(len(board)):     # Scan left to right by column

            if board[r][c] == 0:        # Found the first cell holding 0 (empty)
                return r, c             # Return its (row, col) coordinates

    return None                         # No empty cells left on the board


# Count duplicate numbers--------------------------------
def _duplicate_count(values):

    filled = [value for value in values if value != 0]  # Ignore empty cells (0) in a group

    return len(filled) - len(set(filled))  # Extra copies beyond unique filled values (0 = no duplicates)


# Count all Sudoku conflicts----------------------------------
def count_conflicts(board):

    size = len(board)                   # Board dimension (4, 6, or 9)
    height, width = get_box_size(size)  # Subgrid height and width

    conflicts = 0                       # Running total of duplicate violations

    # Row conflicts
    for row in board:
        conflicts += _duplicate_count(row)  # Add duplicate count for each row

    # Column conflicts
    for c in range(size):

        column = [
            board[r][c] for r in range(size)  # Collect all values in column `c`
        ]

        conflicts += _duplicate_count(column)  # Add duplicate count for column `c`

    # Subgrid conflicts
    for r in range(0, size, height):    # Step through subgrid starting rows
        for c in range(0, size, width): # Step through subgrid starting columns

            box = []

            for i in range(r, r + height):      # Rows in current subgrid
                for j in range(c, c + width):  # Columns in current subgrid

                    box.append(board[i][j])  # Collect cell value into `box`

            conflicts += _duplicate_count(box)  # Add duplicate count for this subgrid

    return conflicts                    # Total conflicts across all rows, columns, and subgrids


# Validate the original Sudoku board--------------------------
def validate_board(board):

    if not isinstance(board, list):     # Board itself must be a list
        return False

    size = len(board)

    if size not in (4, 6, 9):           # Only 4x4, 6x6, and 9x9 grids are supported
        return False

    for row in board:

        if not isinstance(row, list):   # Each row must be a list
            return False

        if len(row) != size:            # Board must be square (N rows of length N)
            return False

        for number in row:

            if type(number) is not int:  # Reject booleans (since bool is a subclass of int in Python) and non-ints
                return False

            if not 0 <= number <= size:  # Cell value must be 0 (empty) or 1..size
                return False

    return count_conflicts(board) == 0  # Valid only if existing clues have zero conflicts


# Check whether the Sudoku is solved---------------------------
def is_solved(board, puzzle=None):

    if not validate_board(board):       # Must be a well-formed, conflict-free board
        return False

    if find_empty_cell(board) is not None:  # Must have no empty (0) cells remaining
        return False

    if puzzle is not None:              # If an original puzzle is given, verify clues weren't changed

        if not validate_board(puzzle):  # Original puzzle must also be valid
            return False

        if len(board) != len(puzzle):   # Solution and puzzle must have the same size
            return False

        for r in range(len(puzzle)):
            for c in range(len(puzzle)):

                if puzzle[r][c] != 0:   # For every fixed clue in the original puzzle

                    if board[r][c] != puzzle[r][c]:  # Ensure the solution kept the original clue
                        return False

    return True                         # Board is complete, valid, and respects fixed clues