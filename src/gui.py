import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import threading
import queue
import csv

from helpers import get_box_size
from helpers import validate_board
from metrics import ALGORITHMS
from metrics import run_algorithm
from metrics import compare_algorithms

PUZZLES = {
    4: [
        [1, 0, 0, 4],
        [0, 4, 1, 0],
        [0, 1, 4, 0],
        [4, 0, 0, 1]
    ],
    6: [
        [1, 0, 3, 0, 5, 0],
        [0, 5, 0, 1, 0, 3],
        [2, 0, 4, 0, 6, 0],
        [0, 6, 0, 2, 0, 4],
        [3, 0, 5, 0, 1, 0],
        [0, 1, 0, 3, 0, 5]
    ],
    9: [
        [5, 3, 0, 0, 7, 0, 0, 0, 0],
        [6, 0, 0, 1, 9, 5, 0, 0, 0],
        [0, 9, 8, 0, 0, 0, 0, 6, 0],
        [8, 0, 0, 0, 6, 0, 0, 0, 3],
        [4, 0, 0, 8, 0, 3, 0, 0, 1],
        [7, 0, 0, 0, 2, 0, 0, 0, 6],
        [0, 6, 0, 0, 0, 0, 2, 8, 0],
        [0, 0, 0, 4, 1, 9, 0, 0, 5],
        [0, 0, 0, 0, 8, 0, 0, 7, 9]
    ]
}


class SudokuGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Intelligent Sudoku Solver")
        self.root.geometry("950x750")

        self.size = tk.IntVar(value=4)
        self.algorithm = tk.StringVar(value="Backtracking")
        self.status = tk.StringVar(value="Ready")
        self.entries = []
        self.output = []
        self.results = []
        self.tasks = queue.Queue()
        self.controls = []

        ttk.Label(
            root,
            text="Intelligent Sudoku Solver",
            font=("Arial", 24, "bold")
        ).pack(pady=15)

        toolbar = ttk.Frame(root)
        toolbar.pack(pady=10)

        ttk.Label(toolbar, text="Grid Size:").pack(side="left")

        self.size_box = ttk.Combobox(
            toolbar,
            textvariable=self.size,
            values=[4, 6, 9],
            width=5,
            state="readonly"
        )
        self.size_box.pack(side="left", padx=10)
        self.size_box.bind(
            "<<ComboboxSelected>>",
            lambda event: self.build_grid()
        )

        ttk.Label(toolbar, text="Algorithm:").pack(side="left")

        self.algorithm_box = ttk.Combobox(
            toolbar,
            textvariable=self.algorithm,
            values=list(ALGORITHMS.keys()),
            state="readonly",
            width=15
        )
        self.algorithm_box.pack(side="left", padx=10)

        boards = ttk.Frame(root)
        boards.pack(pady=10)

        self.input_frame = ttk.LabelFrame(
            boards, text="Input Puzzle", padding=10
        )
        self.input_frame.pack(side="left", padx=15)

        self.output_frame = ttk.LabelFrame(
            boards, text="Result", padding=10
        )
        self.output_frame.pack(side="left", padx=15)

        buttons = ttk.Frame(root)
        buttons.pack(pady=10)

        actions = [
            ("Load Puzzle", self.load_puzzle),
            ("Clear", self.build_grid),
            ("Solve", lambda: self.start(False)),
            ("Compare All", lambda: self.start(True)),
            ("Export Results", self.export_results)
        ]

        for text, command in actions:
            button = ttk.Button(
                buttons, text=text, command=command
            )
            button.pack(side="left", padx=5)
            self.controls.append(button)

        columns = (
            "Algorithm", "Success", "Time (s)",
            "Memory (KiB)", "Iterations",
            "Backtracks", "Conflicts"
        )

        self.table = ttk.Treeview(
            root,
            columns=columns,
            show="headings",
            height=4
        )

        for col in columns:
            self.table.heading(col, text=col)
            self.table.column(col, width=115, anchor="center")

        self.table.pack(padx=15, pady=10, fill="x")
        self.table.bind("<<TreeviewSelect>>", self.select_result)

        ttk.Label(
            root, textvariable=self.status
        ).pack(pady=10)

        self.build_grid()

    def build_grid(self):
        for frame in (self.input_frame, self.output_frame):
            for widget in frame.winfo_children():
                widget.destroy()

        self.entries = []
        self.output = []
        self.results = []
        self.clear_table()

        size = self.size.get()
        height, width = get_box_size(size)

        for r in range(size):
            entry_row = []
            output_row = []

            for c in range(size):
                color = (
                    "#e2e8f0"
                    if (r // height + c // width) % 2 == 0
                    else "#ffffff"
                )

                entry = tk.Entry(
                    self.input_frame,
                    width=3,
                    font=("Arial", 16),
                    justify="center",
                    bg=color,
                    fg="black",
                    relief="solid",
                    bd=1
                )
                entry.grid(row=r, column=c, ipady=5)
                entry_row.append(entry)

                label = tk.Label(
                    self.output_frame,
                    width=3,
                    font=("Arial", 16),
                    bg=color,
                    fg="black",
                    relief="solid",
                    bd=1
                )
                label.grid(row=r, column=c, ipady=5)
                output_row.append(label)

            self.entries.append(entry_row)
            self.output.append(output_row)

        self.status.set("Ready")

    def load_puzzle(self):
        self.build_grid()
        puzzle = PUZZLES[self.size.get()]

        for r in range(len(puzzle)):
            for c in range(len(puzzle)):
                if puzzle[r][c] != 0:
                    self.entries[r][c].insert(0, puzzle[r][c])

        self.status.set("Puzzle loaded")

    def read_board(self):
        board = []

        for entry_row in self.entries:
            row = []

            for entry in entry_row:
                value = entry.get().strip()
                row.append(int(value) if value else 0)

            board.append(row)

        if not validate_board(board):
            raise ValueError("Invalid Sudoku puzzle")

        return board

    def display_board(self, board):
        for r in range(self.size.get()):
            for c in range(self.size.get()):
                value = board[r][c] if board is not None else 0
                self.output[r][c].config(
                    text=str(value) if value else "",
                    fg="black" if self.entries[r][c].get().strip()
                    not in ("", "0") else "#2563eb"
                )

    def clear_table(self):
        for item in self.table.get_children():
            self.table.delete(item)

    def set_busy(self, busy):
        state = "disabled" if busy else "normal"

        for button in self.controls:
            button.config(state=state)

        for row in self.entries:
            for entry in row:
                entry.config(state=state)

        box_state = "disabled" if busy else "readonly"
        self.size_box.config(state=box_state)
        self.algorithm_box.config(state=box_state)

    def start(self, compare):
        try:
            puzzle = self.read_board()
        except ValueError:
            messagebox.showerror(
                "Error", "Enter a valid Sudoku puzzle"
            )
            return

        name = self.algorithm.get()
        self.results = []
        self.clear_table()
        self.display_board(None)
        self.set_busy(True)
        self.status.set("Solving puzzle...")

        thread = threading.Thread(
            target=self.worker,
            args=(puzzle, name, compare),
            daemon=True
        )
        thread.start()

        self.root.after(100, self.check_results)

    def worker(self, puzzle, name, compare):
        try:
            if compare:
                results = compare_algorithms(puzzle)
            else:
                results = [run_algorithm(puzzle, name)]

            self.tasks.put(("success", results))
        except Exception as error:
            self.tasks.put(("error", str(error)))

    def check_results(self):
        try:
            state, data = self.tasks.get_nowait()
        except queue.Empty:
            self.root.after(100, self.check_results)
            return

        self.set_busy(False)

        if state == "error":
            messagebox.showerror("Error", data)
            self.status.set("Execution failed")
            return

        self.results = data
        self.show_results()

    def show_results(self):
        self.clear_table()

        for i, result in enumerate(self.results):
            self.table.insert(
                "",
                "end",
                iid=str(i),
                values=(
                    result["algorithm"],
                    "Yes" if result["success"] else "No",
                    f'{result["execution_time"]:.6f}',
                    f'{result["memory_kib"]:.2f}',
                    f'{result["iterations"]} '
                    f'{result["iteration_unit"]}',
                    result["backtracks"]
                    if result["backtracks"] is not None else "-",
                    result["conflicts"]
                    if result["conflicts"] is not None else "-"
                )
            )

        if self.results:
            index = next(
                (i for i, r in enumerate(self.results)
                 if r["success"]),
                0
            )

            self.table.selection_set(str(index))
            self.select_result()

    def select_result(self, event=None):
        selected = self.table.selection()

        if not selected:
            return

        result = self.results[int(selected[0])]
        self.display_board(result["solution"])

        if result["success"]:
            self.status.set(
                result["algorithm"] + ": Sudoku solved successfully"
            )
        else:
            self.status.set(
                result["algorithm"] + ": Solution not found"
            )

    def export_results(self):
        if not self.results:
            messagebox.showwarning(
                "Warning", "No results to export"
            )
            return

        path = filedialog.asksaveasfilename(
            defaultextension=".csv",
            filetypes=[("CSV Files", "*.csv")]
        )

        if not path:
            return

        fields = [
            key for key in self.results[0]
            if key != "solution"
        ]

        try:
            with open(path, "w", newline="", encoding="utf-8") as file:
                writer = csv.DictWriter(
                    file, fieldnames=fields, extrasaction="ignore"
                )
                writer.writeheader()
                writer.writerows(self.results)

            messagebox.showinfo(
                "Success", "Results exported successfully"
            )
        except OSError as error:
            messagebox.showerror("Error", str(error))

