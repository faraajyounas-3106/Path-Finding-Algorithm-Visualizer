

import tkinter as tk
from tkinter import ttk, messagebox
from algorithms import PathfindingAlgorithms


# ── Animation speed (milliseconds per step) ──────────────────────────────────
VISIT_DELAY_MS  = 18   # delay between visited cell reveals
PATH_DELAY_MS   = 35   # delay between path cell reveals (slower = more dramatic)


class PathfindingGUI:
    """Main GUI class for pathfinding visualization"""

    # ── Colour palette ────────────────────────────────────────────────────────
    COLOR_FREE       = "#F5F6FA"    # Off-white — free cells
    COLOR_BLOCKED    = "#2C3E50"    # Dark slate — blocked cells
    COLOR_START      = "#27AE60"    # Emerald green — start
    COLOR_GOAL       = "#E74C3C"    # Crimson red — goal
    COLOR_VISITED    = "#5DADE2"    # Sky blue — visited wave
    COLOR_VISITED_DK = "#2980B9"    # Deeper blue — visited (darkening effect)
    COLOR_PATH       = "#F39C12"    # Amber — final path
    COLOR_PATH_DK    = "#D35400"    # Dark orange — path head (leading cell)
    COLOR_GRID_LINE  = "#CDD4E0"    # Soft gray grid lines
    BG_PANEL         = "#1E272E"    # Dark sidebar background
    BG_ROOT          = "#1E272E"

    def __init__(self, root, grid_size=(20, 20)):
        self.root = root
        self.root.title("Pathfinding Visualizer — AI Assignment")
        self.root.configure(bg=self.BG_ROOT)

        # Grid configuration
        self.rows = grid_size[0]
        self.cols = grid_size[1]
        self.cell_size = max(14, min(30, 600 // max(self.rows, self.cols)))

        # Grid data (0 = free, 1 = blocked)
        self.grid = []
        for i in range(self.rows):
            row = [None] * self.cols
            for j in range(self.cols):
                row[j] = 0
            new_grid = [None] * (len(self.grid) + 1)
            for k in range(len(self.grid)):
                new_grid[k] = self.grid[k]
            new_grid[len(self.grid)] = row
            self.grid = new_grid

        # Special positions
        self.start = None
        self.goal  = None

        # Visualization state
        self.visited_cells = {}
        self.path_cells    = {}

        # Animation state
        self._animation_id  = None   # pending after() callback id
        self._animating     = False

        # Cell rectangles for canvas (2-D list of canvas item ids)
        self.cell_rects = []
        for i in range(self.rows):
            row = [None] * self.cols
            new_rects = [None] * (len(self.cell_rects) + 1)
            for k in range(len(self.cell_rects)):
                new_rects[k] = self.cell_rects[k]
            new_rects[len(self.cell_rects)] = row
            self.cell_rects = new_rects

        # Algorithm selection
        self.selected_algorithm = tk.StringVar(value="BFS")

        self._setup_ui()
        self._draw_grid()

    # ── UI Construction ───────────────────────────────────────────────────────

    def _setup_ui(self):
        """Build all UI widgets."""
        # ── Left: Canvas ──────────────────────────────────────────────────────
        canvas_frame = tk.Frame(self.root, bg=self.BG_ROOT, padx=10, pady=10)
        canvas_frame.grid(row=0, column=0, sticky="nsew")

        title = tk.Label(canvas_frame,
                         text="Pathfinding Visualizer",
                         font=("Segoe UI", 18, "bold"),
                         fg="#ECF0F1", bg=self.BG_ROOT)
        title.pack(anchor="w", pady=(0, 6))

        sub = tk.Label(canvas_frame,
                       text="AI2002 — BFS · DFS · UCS · A*",
                       font=("Segoe UI", 9),
                       fg="#95A5A6", bg=self.BG_ROOT)
        sub.pack(anchor="w", pady=(0, 8))

        self.canvas = tk.Canvas(canvas_frame,
                                width=self.cols * self.cell_size + 1,
                                height=self.rows * self.cell_size + 1,
                                bg=self.COLOR_FREE,
                                highlightthickness=2,
                                highlightbackground="#34495E")
        self.canvas.pack()
        self.canvas.bind("<Button-1>", self._on_canvas_click)

        # Legend
        legend_frame = tk.Frame(canvas_frame, bg=self.BG_ROOT)
        legend_frame.pack(anchor="w", pady=(8, 0))
        legend_items = [
            (self.COLOR_START,   "Start"),
            (self.COLOR_GOAL,    "Goal"),
            (self.COLOR_BLOCKED, "Blocked"),
            (self.COLOR_VISITED, "Visited"),
            (self.COLOR_PATH,    "Path"),
            (self.COLOR_FREE,    "Free"),
        ]
        for color, label in legend_items:
            box = tk.Frame(legend_frame, bg=color, width=14, height=14,
                           relief="flat", bd=1,
                           highlightthickness=1,
                           highlightbackground="#34495E")
            box.pack(side="left", padx=(2, 2))
            tk.Label(legend_frame, text=label,
                     font=("Segoe UI", 8), fg="#BDC3C7",
                     bg=self.BG_ROOT).pack(side="left", padx=(0, 8))

        # ── Right: Control Panel ──────────────────────────────────────────────
        panel = tk.Frame(self.root, bg="#252D38", padx=14, pady=14,
                         relief="flat")
        panel.grid(row=0, column=1, sticky="nsew", padx=(0, 10), pady=10)

        def section(text):
            tk.Label(panel, text=text,
                     font=("Segoe UI", 10, "bold"),
                     fg="#ECF0F1", bg="#252D38").pack(anchor="w", pady=(10, 2))
            tk.Frame(panel, bg="#34495E", height=1).pack(fill="x", pady=(0, 6))

        # ── Set Positions ─────────────────────────────────────────────────────
        section("Set Positions")

        btn_frame = tk.Frame(panel, bg="#252D38")
        btn_frame.pack(fill="x")

        self.start_btn = self._make_button(btn_frame, "📍 Set Start",
                                           self._set_start_mode, "#27AE60")
        self.start_btn.pack(fill="x", pady=2)

        self.goal_btn = self._make_button(btn_frame, "🎯 Set Goal",
                                          self._set_goal_mode, "#E74C3C")
        self.goal_btn.pack(fill="x", pady=2)

        self.pos_label = tk.Label(panel,
                                  text="Start: —    Goal: —",
                                  font=("Segoe UI", 8),
                                  fg="#7F8C8D", bg="#252D38")
        self.pos_label.pack(anchor="w", pady=(2, 0))

        # ── Algorithm Selection ───────────────────────────────────────────────
        section("Algorithm")

        algo_colors = {
            "BFS":           "#1ABC9C",
            "DFS":           "#9B59B6",
            "UCS":           "#E67E22",
            "A* (Manhattan)":"#3498DB",
            "A* (Euclidean)":"#E91E63",
        }
        for algo, color in algo_colors.items():
            rb = tk.Radiobutton(panel, text=algo,
                                variable=self.selected_algorithm,
                                value=algo,
                                font=("Segoe UI", 9),
                                fg=color, bg="#252D38",
                                activebackground="#252D38",
                                activeforeground=color,
                                selectcolor="#1A222E",
                                indicatoron=True)
            rb.pack(anchor="w", pady=1)

        # ── Animation Speed ───────────────────────────────────────────────────
        section("Animation Speed")
        speed_frame = tk.Frame(panel, bg="#252D38")
        speed_frame.pack(fill="x")
        tk.Label(speed_frame, text="Fast", font=("Segoe UI", 8),
                 fg="#7F8C8D", bg="#252D38").pack(side="left")
        self.speed_var = tk.IntVar(value=VISIT_DELAY_MS)
        speed_scale = tk.Scale(speed_frame, from_=1, to=100,
                               orient="horizontal",
                               variable=self.speed_var,
                               bg="#252D38", fg="#ECF0F1",
                               highlightthickness=0,
                               troughcolor="#1A222E",
                               sliderrelief="flat",
                               length=120,
                               showvalue=False)
        speed_scale.pack(side="left", padx=4)
        tk.Label(speed_frame, text="Slow", font=("Segoe UI", 8),
                 fg="#7F8C8D", bg="#252D38").pack(side="left")

        # ── Action Buttons ────────────────────────────────────────────────────
        section("Actions")

        self.run_btn = self._make_button(panel, "▶  Run Algorithm",
                                         self._run_algorithm, "#3498DB")
        self.run_btn.pack(fill="x", pady=3)

        self._make_button(panel, "🎲 Random Block",
                          self._random_block, "#8E44AD").pack(fill="x", pady=2)

        self._make_button(panel, "⟳  Clear Visualization",
                          self._clear_visualization, "#7F8C8D").pack(fill="x", pady=2)

        self._make_button(panel, "✕  Reset Grid",
                          self._reset_grid, "#7F8C8D").pack(fill="x", pady=2)

        # ── Results Panel ─────────────────────────────────────────────────────
        section("Results")

        result_card = tk.Frame(panel, bg="#1A222E",
                               padx=8, pady=8, relief="flat")
        result_card.pack(fill="x", pady=(0, 4))

        self.result_algo   = tk.Label(result_card, text="—",
                                      font=("Segoe UI", 10, "bold"),
                                      fg="#ECF0F1", bg="#1A222E")
        self.result_algo.pack(anchor="w")

        self.result_status = tk.Label(result_card, text="Run an algorithm to see results",
                                      font=("Segoe UI", 9),
                                      fg="#7F8C8D", bg="#1A222E",
                                      wraplength=180, justify="left")
        self.result_status.pack(anchor="w", pady=(2, 4))

        # Stat cards
        stats_frame = tk.Frame(result_card, bg="#1A222E")
        stats_frame.pack(fill="x")

        self._stat_labels = {}
        stat_defs = [
            ("path_len",   "Path Length",  "#F39C12"),
            ("visited",    "Cells Visited","#5DADE2"),
            ("cost",       "Path Cost",    "#1ABC9C"),
        ]
        for key, label, color in stat_defs:
            card = tk.Frame(stats_frame, bg="#252D38", padx=6, pady=4)
            card.pack(side="left", padx=2, fill="both", expand=True)
            val_lbl = tk.Label(card, text="—",
                               font=("Segoe UI", 13, "bold"),
                               fg=color, bg="#252D38")
            val_lbl.pack()
            tk.Label(card, text=label,
                     font=("Segoe UI", 7),
                     fg="#7F8C8D", bg="#252D38").pack()
            self._stat_labels[key] = val_lbl

        # Mode indicator
        self.mode_label = tk.Label(panel, text="Mode: Click to Toggle Cells",
                                   font=("Segoe UI", 8, "italic"),
                                   fg="#5D6D7E", bg="#252D38")
        self.mode_label.pack(anchor="w", pady=(8, 0))

        # Mode tracking
        self.mode = "toggle"

    def _make_button(self, parent, text, command, color):
        """Create a styled flat button."""
        btn = tk.Button(parent, text=text, command=command,
                        font=("Segoe UI", 9, "bold"),
                        fg="white", bg=color,
                        activebackground=color,
                        activeforeground="white",
                        relief="flat", bd=0,
                        padx=10, pady=6,
                        cursor="hand2")
        # Hover effect
        def on_enter(e, b=btn, c=color):
            # lighten slightly on hover
            b.configure(bg=self._lighten(c))
        def on_leave(e, b=btn, c=color):
            b.configure(bg=c)
        btn.bind("<Enter>", on_enter)
        btn.bind("<Leave>", on_leave)
        return btn

    @staticmethod
    def _lighten(hex_color, amount=30):
        """Lighten a hex color by adding `amount` to each RGB channel."""
        hex_color = hex_color.lstrip("#")
        r, g, b = int(hex_color[0:2], 16), int(hex_color[2:4], 16), int(hex_color[4:6], 16)
        r = min(255, r + amount)
        g = min(255, g + amount)
        b = min(255, b + amount)
        return f"#{r:02X}{g:02X}{b:02X}"

    # ── Grid Drawing ──────────────────────────────────────────────────────────

    def _draw_grid(self):
        """Redraw the entire grid canvas."""
        self.canvas.delete("all")
        cs = self.cell_size
        for i in range(self.rows):
            for j in range(self.cols):
                x1, y1 = j * cs, i * cs
                x2, y2 = x1 + cs, y1 + cs
                color = self._cell_color(i, j)
                rect = self.canvas.create_rectangle(
                    x1, y1, x2, y2,
                    fill=color, outline=self.COLOR_GRID_LINE, width=1)
                self.cell_rects[i][j] = rect

    def _cell_color(self, row, col):
        """Return the colour a cell should display given its current state."""
        pos = (row, col)
        if pos == self.start:
            return self.COLOR_START
        if pos == self.goal:
            return self.COLOR_GOAL
        if pos in self.path_cells:
            return self.COLOR_PATH
        if pos in self.visited_cells:
            return self.COLOR_VISITED
        if self.grid[row][col] == 1:
            return self.COLOR_BLOCKED
        return self.COLOR_FREE

    def _update_cell(self, row, col):
        """Repaint a single cell without full redraw."""
        self.canvas.itemconfig(self.cell_rects[row][col],
                               fill=self._cell_color(row, col))

    # ── Event Handlers ────────────────────────────────────────────────────────

    def _on_canvas_click(self, event):
        if self._animating:
            return
        cs = self.cell_size
        col = event.x // cs
        row = event.y // cs
        if not (0 <= row < self.rows and 0 <= col < self.cols):
            return

        if self.mode == "toggle":
            if (row, col) != self.start and (row, col) != self.goal:
                self.grid[row][col] = 0 if self.grid[row][col] == 1 else 1
                self._update_cell(row, col)

        elif self.mode == "set_start":
            old = self.start
            self.start = (row, col)
            if old:
                self._update_cell(old[0], old[1])
            self._update_cell(row, col)
            self._update_pos_label()
            self.mode = "toggle"
            self.mode_label.config(text="Mode: Click to Toggle Cells")

        elif self.mode == "set_goal":
            old = self.goal
            self.goal = (row, col)
            if old:
                self._update_cell(old[0], old[1])
            self._update_cell(row, col)
            self._update_pos_label()
            self.mode = "toggle"
            self.mode_label.config(text="Mode: Click to Toggle Cells")

    def _set_start_mode(self):
        if self._animating:
            return
        self.mode = "set_start"
        self.mode_label.config(text="Mode: Click a cell to set START")

    def _set_goal_mode(self):
        if self._animating:
            return
        self.mode = "set_goal"
        self.mode_label.config(text="Mode: Click a cell to set GOAL")

    def _update_pos_label(self):
        s = f"({self.start[0]},{self.start[1]})" if self.start else "—"
        g = f"({self.goal[0]},{self.goal[1]})" if self.goal else "—"
        self.pos_label.config(text=f"Start: {s}    Goal: {g}")

    # ── Visualization helpers ─────────────────────────────────────────────────

    def _clear_visualization(self):
        """Clear visited/path overlay but keep blocked cells and positions."""
        if self._animation_id is not None:
            self.root.after_cancel(self._animation_id)
            self._animation_id = None
        self._animating = False
        self.visited_cells = {}
        self.path_cells    = {}
        self._draw_grid()
        self.result_status.config(text="Visualization cleared.", fg="#7F8C8D")
        for k in self._stat_labels:
            self._stat_labels[k].config(text="—")

    def _random_block(self):
        """Randomly block ~30% of free (non-start, non-goal) cells."""
        import random
        if self._animating:
            return
        # Clear any previous visualization
        self.visited_cells = {}
        self.path_cells    = {}
        for i in range(self.rows):
            for j in range(self.cols):
                if (i, j) == self.start or (i, j) == self.goal:
                    continue
                self.grid[i][j] = 1 if random.random() < 0.30 else 0
        self._draw_grid()
        self.result_status.config(text="Random obstacles placed.", fg="#9B59B6")

    def _reset_grid(self):
        """Reset entire grid to blank state."""
        if self._animation_id is not None:
            self.root.after_cancel(self._animation_id)
            self._animation_id = None
        self._animating = False
        for i in range(self.rows):
            for j in range(self.cols):
                self.grid[i][j] = 0
        self.start = None
        self.goal  = None
        self.visited_cells = {}
        self.path_cells    = {}
        self._draw_grid()
        self._update_pos_label()
        self.result_status.config(text="Grid reset.", fg="#7F8C8D")
        self.result_algo.config(text="—")
        for k in self._stat_labels:
            self._stat_labels[k].config(text="—")

    # ── Algorithm Execution ───────────────────────────────────────────────────

    def _run_algorithm(self):
        """Validate, run selected algorithm, then animate results."""
        if self._animating:
            return

        if self.start is None:
            messagebox.showerror("Error", "Please set a START position.")
            return
        if self.goal is None:
            messagebox.showerror("Error", "Please set a GOAL position.")
            return
        if self.grid[self.start[0]][self.start[1]] == 1:
            messagebox.showerror("Error", "Start cell is blocked!")
            return
        if self.grid[self.goal[0]][self.goal[1]] == 1:
            messagebox.showerror("Error", "Goal cell is blocked!")
            return

        # Clear previous viz
        self.visited_cells = {}
        self.path_cells    = {}
        self._draw_grid()

        algo = self.selected_algorithm.get()
        pathfinder = PathfindingAlgorithms(self.grid, self.start, self.goal)

        path    = []
        visited = []
        cost    = 0

        try:
            if algo == "BFS":
                path, visited = pathfinder.bfs()
                cost = len(path) - 1 if path else 0   # BFS: cost = steps
            elif algo == "DFS":
                path, visited = pathfinder.dfs()
                cost = len(path) - 1 if path else 0
            elif algo == "UCS":
                path, visited, cost = pathfinder.ucs()
            elif algo == "A* (Manhattan)":
                path, visited, cost = pathfinder.astar('manhattan')
            elif algo == "A* (Euclidean)":
                path, visited, cost = pathfinder.astar('euclidean')

        except Exception as e:
            messagebox.showerror("Algorithm Error", str(e))
            return

        self.result_algo.config(text=algo)
        self._stat_labels["visited"].config(text=str(len(visited)))

        if not path:
            self.result_status.config(
                text="❌  No path found! Start and Goal are disconnected.",
                fg="#E74C3C")
            self._stat_labels["path_len"].config(text="0")
            self._stat_labels["cost"].config(text="N/A")
            # Still animate the visited exploration
            self._animate_visited(visited, [], algo, cost, 0)
        else:
            self.result_status.config(
                text="✅  Path found! Animating…",
                fg="#2ECC71")
            self._animate_visited(visited, path, algo, cost, 0)

    # ── Animation Pipeline ────────────────────────────────────────────────────

    def _animate_visited(self, visited, path, algo, cost, index):
        """Reveal visited cells one by one, then trigger path animation."""
        self._animating = True
        delay = self.speed_var.get()

        if index < len(visited):
            pos = visited[index]
            # Don't overwrite start/goal colours
            if pos != self.start and pos != self.goal:
                self.visited_cells[pos] = True
                self.canvas.itemconfig(self.cell_rects[pos[0]][pos[1]],
                                       fill=self.COLOR_VISITED)
            self._animation_id = self.root.after(
                delay,
                lambda: self._animate_visited(visited, path, algo, cost, index + 1)
            )
        else:
            # Visited animation done — now animate the path
            self._animation_id = self.root.after(
                120,
                lambda: self._animate_path(path, algo, cost, 0)
            )

    def _animate_path(self, path, algo, cost, index):
        """Reveal path cells one by one with a trailing head effect."""
        delay = max(1, self.speed_var.get() * 2)

        if index < len(path):
            pos = path[index]

            # Paint previous head back to normal path colour
            if index > 0:
                prev = path[index - 1]
                if prev != self.start and prev != self.goal:
                    self.canvas.itemconfig(self.cell_rects[prev[0]][prev[1]],
                                           fill=self.COLOR_PATH)

            # Paint current cell as head
            if pos != self.start and pos != self.goal:
                self.path_cells[pos] = True
                self.canvas.itemconfig(self.cell_rects[pos[0]][pos[1]],
                                       fill=self.COLOR_PATH_DK)

            self._animation_id = self.root.after(
                delay,
                lambda: self._animate_path(path, algo, cost, index + 1)
            )
        else:
            # Fix last cell colour
            if path:
                last = path[-1]
                if last != self.start and last != self.goal:
                    self.canvas.itemconfig(self.cell_rects[last[0]][last[1]],
                                           fill=self.COLOR_PATH)
            self._animating = False
            self._show_final_results(algo, path, cost)

    def _show_final_results(self, algo, path, cost):
        """Update result panel with final stats."""
        cost_label = f"{cost:.2f}" if isinstance(cost, float) else str(cost)
        path_len = len(path) if path else 0

        if path:
            self.result_status.config(
                text=f"✅  Path found — {path_len} cells.",
                fg="#2ECC71")
        else:
            self.result_status.config(
                text="❌  No path found.",
                fg="#E74C3C")

        self._stat_labels["path_len"].config(text=str(path_len))
        self._stat_labels["cost"].config(text=cost_label if path else "N/A")


# ── Entry Point ───────────────────────────────────────────────────────────────

def main():
    root = tk.Tk()
    root.configure(bg="#1E272E")

    # Grid size dialog
    size_win = tk.Toplevel(root)
    size_win.title("Grid Size")
    size_win.geometry("320x180")
    size_win.configure(bg="#1E272E")
    size_win.resizable(False, False)

    tk.Label(size_win, text="Choose Grid Size",
             font=("Segoe UI", 13, "bold"),
             fg="#ECF0F1", bg="#1E272E").pack(pady=(18, 4))
    tk.Label(size_win, text="Rows and columns must be between 10 and 50",
             font=("Segoe UI", 8), fg="#7F8C8D", bg="#1E272E").pack()

    frame = tk.Frame(size_win, bg="#1E272E")
    frame.pack(pady=14)

    def lbl(text):
        return tk.Label(frame, text=text, font=("Segoe UI", 9),
                        fg="#BDC3C7", bg="#1E272E")

    def entry_box(default):
        e = tk.Entry(frame, width=6, font=("Segoe UI", 10),
                     justify="center",
                     bg="#252D38", fg="#ECF0F1",
                     insertbackground="white",
                     relief="flat", bd=4)
        e.insert(0, default)
        return e

    lbl("Rows:").grid(row=0, column=0, padx=6, sticky="e")
    rows_entry = entry_box("20")
    rows_entry.grid(row=0, column=1, padx=6)

    lbl("Cols:").grid(row=1, column=0, padx=6, sticky="e", pady=6)
    cols_entry = entry_box("20")
    cols_entry.grid(row=1, column=1, padx=6)

    grid_size = [20, 20]

    def start_gui():
        try:
            r = int(rows_entry.get())
            c = int(cols_entry.get())
            if r < 10 or r > 50 or c < 10 or c > 50:
                messagebox.showerror("Invalid Size",
                                     "Both dimensions must be 10 – 50.",
                                     parent=size_win)
                return
            grid_size[0] = r
            grid_size[1] = c
            size_win.destroy()
        except ValueError:
            messagebox.showerror("Invalid Input",
                                 "Please enter whole numbers.",
                                 parent=size_win)

    tk.Button(size_win, text="Start",
              command=start_gui,
              font=("Segoe UI", 10, "bold"),
              fg="white", bg="#3498DB",
              activebackground="#2980B9",
              activeforeground="white",
              relief="flat", padx=20, pady=6).pack()

    root.wait_window(size_win)

    app = PathfindingGUI(root, grid_size=(grid_size[0], grid_size[1]))
    root.mainloop()


if __name__ == "__main__":
    main()
