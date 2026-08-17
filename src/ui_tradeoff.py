"""
ui_tradeoff.py
==============

Tkinter GUI to run the BM25 recall evaluation and generate tradeoff graphs.

Usage:
    python src/ui_tradeoff.py

Requires:
    - tkinter (standard library)
    - the same dependencies as eval_recall.py / plot_tradeoff.py
"""

import subprocess
import sys
import tkinter as tk
from tkinter import ttk, messagebox


def run_eval_and_plot(log_box, klist: str, limit, limit_fraction) -> None:
    """
    Run eval_recall.py followed by plot_tradeoff.py as subprocesses.
    log_box is a tkinter Text widget where progress messages are appended.
    """
    python = sys.executable

    # Build the eval command with the current GUI inputs
    cmd_eval = [python, "src/eval_recall.py", "--klist", klist]
    if limit:
        cmd_eval += ["--limit", str(limit)]
    if limit_fraction:
        cmd_eval += ["--limit_fraction", str(limit_fraction)]

    cmd_plot = [python, "src/plot_tradeoff.py"]

    log_box.insert(tk.END, "Running eval...\n")
    log_box.see(tk.END)
    subprocess.run(cmd_eval, check=True)

    log_box.insert(tk.END, "Eval done. Plotting graphs...\n")
    log_box.see(tk.END)
    subprocess.run(cmd_plot, check=True)

    log_box.insert(tk.END, "Graphs saved to data/generated/results/\n")
    log_box.see(tk.END)


def main() -> None:
    """Build and run the Tkinter GUI."""
    root = tk.Tk()
    root.title("BM25 Tradeoff Runner")

    frame = ttk.Frame(root, padding=12)
    frame.grid(row=0, column=0, sticky="nsew")

    # k list input
    ttk.Label(frame, text="k list (comma-separated)").grid(row=0, column=0, sticky="w")
    klist_var = tk.StringVar(value="1,5,10,20")
    ttk.Entry(frame, textvariable=klist_var, width=30).grid(row=0, column=1, sticky="w")

    # Optional claim limit input
    ttk.Label(frame, text="Limit (#claims)").grid(row=1, column=0, sticky="w")
    limit_var = tk.StringVar(value="")
    ttk.Entry(frame, textvariable=limit_var, width=15).grid(row=1, column=1, sticky="w")

    # Optional fraction-of-dev-set input
    ttk.Label(frame, text="Limit fraction (0-1)").grid(row=2, column=0, sticky="w")
    limit_frac_var = tk.StringVar(value="0.5")
    ttk.Entry(frame, textvariable=limit_frac_var, width=15).grid(row=2, column=1, sticky="w")

    # Output log area
    log_box = tk.Text(frame, width=60, height=10)
    log_box.grid(row=4, column=0, columnspan=2, pady=(10, 0))

    def on_run() -> None:
        """Validate inputs and invoke the eval + plot subprocesses."""
        klist = klist_var.get().strip()
        limit = limit_var.get().strip()
        limit_fraction = limit_frac_var.get().strip()

        try:
            limit_val = int(limit) if limit else None
            limit_frac_val = float(limit_fraction) if limit_fraction else None
        except ValueError:
            messagebox.showerror("Invalid Input", "Limit must be int, fraction must be float.")
            return

        if not klist:
            messagebox.showerror("Invalid Input", "k list cannot be empty.")
            return

        try:
            run_eval_and_plot(log_box, klist, limit_val, limit_frac_val)
        except subprocess.CalledProcessError as e:
            messagebox.showerror("Error", f"Command failed: {e}")

    ttk.Button(frame, text="Run Eval + Plot", command=on_run).grid(
        row=3, column=0, columnspan=2, pady=8
    )

    root.mainloop()


if __name__ == "__main__":
    main()