"""
Advanced Aesthetic Calculator (Python 3.12+ Compatible)
--------------------------------------------------------
Features:
- Safe math evaluation using AST (no eval)
- Supports +, -, *, /, %, **, parentheses
- Functions: sqrt, sin, cos, tan, log, log10, factorial, pow, pi, e, abs, round
- Error handling and keyboard shortcuts
- Modern themed UI with ttkbootstrap
- History panel with click-to-reuse feature
"""

import tkinter as tk
from tkinter import messagebox
import ttkbootstrap as ttk
from ttkbootstrap import Style
import ast
import operator
import math



ALLOWED_FUNCS = {
    'sqrt': math.sqrt,
    'sin': math.sin,
    'cos': math.cos,
    'tan': math.tan,
    'log': math.log,
    'log10': math.log10,
    'factorial': math.factorial,
    'pow': pow,
    'abs': abs,
    'round': round,
    'pi': math.pi,
    'e': math.e,
}

ALLOWED_BINOPS = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
    ast.Pow: operator.pow,
    ast.Mod: operator.mod,
    ast.FloorDiv: operator.floordiv,
}

ALLOWED_UNARYOPS = {
    ast.UAdd: lambda x: x,
    ast.USub: operator.neg,
}


def safe_eval(expr: str):
    """Safely evaluate math expressions."""
    expr = expr.replace('×', '*').replace('÷', '/')
    expr = expr.replace('%', '/100')

    try:
        tree = ast.parse(expr, mode='eval')
    except SyntaxError:
        raise ValueError("Syntax Error")

    def _eval(node):
        if isinstance(node, ast.Expression):
            return _eval(node.body)
        if isinstance(node, ast.Constant):
            if isinstance(node.value, (int, float)):
                return node.value
            raise ValueError("Invalid constant")
        if isinstance(node, ast.BinOp):
            op_type = type(node.op)
            if op_type not in ALLOWED_BINOPS:
                raise ValueError("Unsupported operator")
            left = _eval(node.left)
            right = _eval(node.right)
            try:
                return ALLOWED_BINOPS[op_type](left, right)
            except Exception as e:
                raise ValueError(str(e))
        if isinstance(node, ast.UnaryOp):
            op_type = type(node.op)
            if op_type not in ALLOWED_UNARYOPS:
                raise ValueError("Unsupported unary operator")
            return ALLOWED_UNARYOPS[op_type](_eval(node.operand))
        if isinstance(node, ast.Call):
            if isinstance(node.func, ast.Name):
                name = node.func.id
                if name in ALLOWED_FUNCS:
                    func = ALLOWED_FUNCS[name]
                    args = [_eval(a) for a in node.args]
                    return func(*args)
            raise ValueError("Unsupported function")
        if isinstance(node, ast.Name):
            if node.id in ALLOWED_FUNCS and isinstance(ALLOWED_FUNCS[node.id], (int, float)):
                return ALLOWED_FUNCS[node.id]
            raise ValueError("Unknown identifier")
        raise ValueError("Invalid expression")

    result = _eval(tree)
    if isinstance(result, float) and (math.isinf(result) or math.isnan(result)):
        raise ValueError("Math error")
    return result


# ---------------- Calculator Class ----------------

class Calculator(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Modern Aesthetic Calculator")
        self.geometry("460x560")
        self.resizable(False, False)

        # ttkbootstrap style (dark mode)
        self.style = Style("cyborg")  # you can change to "flatly", "darkly", "minty", etc.
        self.configure(bg=self.style.colors.bg)

        self.expr_var = tk.StringVar()
        self.result_var = tk.StringVar()
        self.history = []

        self._create_widgets()
        self._bind_keys()

    def _create_widgets(self):
        # Display Frame
        disp_frame = ttk.Frame(self, padding=10)
        disp_frame.pack(fill='x', pady=10)

        entry = ttk.Entry(disp_frame, textvariable=self.expr_var, font=("Segoe UI", 22), justify="right")
        entry.pack(fill='x', ipady=10)

        result_lbl = ttk.Label(disp_frame, textvariable=self.result_var, font=("Segoe UI", 14, "italic"),
                               anchor='e', bootstyle="secondary")
        result_lbl.pack(fill='x', pady=(4, 0))

        # Buttons Grid
        btn_frame = ttk.Frame(self)
        btn_frame.pack(side="left", fill='both', expand=True, padx=(10, 5), pady=10)

        buttons = [
            ['C', '⌫', '(', ')'],
            ['7', '8', '9', '÷'],
            ['4', '5', '6', '×'],
            ['1', '2', '3', '-'],
            ['+/-', '0', '.', '+'],
            ['sqrt', 'pow', '%', '=']
        ]

        for r, row in enumerate(buttons):
            btn_frame.rowconfigure(r, weight=1)
            for c, label in enumerate(row):
                btn_frame.columnconfigure(c, weight=1)
                ttk.Button(btn_frame, text=label, bootstyle="info-outline",
                           command=lambda l=label: self._on_button(l)).grid(
                    row=r, column=c, padx=5, pady=5, sticky='nsew')

        # History Panel
        hist_frame = ttk.Labelframe(self, text="History", padding=6, bootstyle="secondary")
        hist_frame.pack(side="right", fill='y', padx=(5, 10), pady=10)

        self.hist_list = tk.Listbox(hist_frame, bg=self.style.colors.inputbg, fg="white",
                                    font=("Consolas", 10), bd=0, highlightthickness=0,
                                    selectbackground=self.style.colors.primary)
        self.hist_list.pack(fill='both', expand=True)
        self.hist_list.bind("<<ListboxSelect>>", self._on_history_select)

    def _bind_keys(self):
        self.bind('<Return>', lambda e: self._on_button('='))
        self.bind('<BackSpace>', lambda e: self._on_button('⌫'))
        for key in '0123456789.+-*/()':
            self.bind(key, lambda e, k=key: self._insert(k))
        self.bind('%', lambda e: self._insert('%'))

    def _insert(self, char):
        self.expr_var.set(self.expr_var.get() + char)

    def _on_button(self, label):
        if label == 'C':
            self.expr_var.set('')
            self.result_var.set('')
        elif label == '⌫':
            self.expr_var.set(self.expr_var.get()[:-1])
        elif label == '+/-':
            cur = self.expr_var.get()
            if cur.startswith('-'):
                self.expr_var.set(cur[1:])
            else:
                self.expr_var.set('-' + cur)
        elif label == 'sqrt':
            self.expr_var.set(self.expr_var.get() + 'sqrt(')
        elif label == 'pow':
            self.expr_var.set(self.expr_var.get() + '**')
        elif label == '%':
            self.expr_var.set(self.expr_var.get() + '%')
        elif label == '=':
            self._calculate()
        else:
            self._insert(label)

    def _calculate(self):
        expr = self.expr_var.get().strip()
        if not expr:
            return
        try:
            result = safe_eval(expr)
            if isinstance(result, float) and result.is_integer():
                result = int(result)
            self.result_var.set(f"= {result}")
            self._add_history(expr, result)
        except Exception as e:
            self.result_var.set("Error")
            messagebox.showerror("Calculation Error", str(e))

    def _add_history(self, expr, result):
        line = f"{expr} = {result}"
        self.history.insert(0, line)
        if len(self.history) > 15:
            self.history.pop()
        self._refresh_history()

    def _refresh_history(self):
        self.hist_list.delete(0, tk.END)
        for item in self.history:
            self.hist_list.insert(tk.END, item)

    def _on_history_select(self, event):
        sel = event.widget.curselection()
        if not sel:
            return
        line = event.widget.get(sel[0])
        expr = line.split('=')[0].strip()
        self.expr_var.set(expr)


if __name__ == "__main__":
    app = Calculator()
    app.mainloop()
