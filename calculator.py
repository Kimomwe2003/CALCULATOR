import tkinter as tk
from tkinter import messagebox, ttk
import math
import re

memory = 0
angle_mode = "DEG"
history = []

# ---------------- Helpers ----------------
def click(value):
    entry.insert(tk.INSERT, str(value))  # insert at cursor

def clear():
    entry_var.set("")

def backspace():
    pos = entry.index(tk.INSERT)
    if pos > 0:
        entry.delete(pos-1)

def process_factorials(expr):
    expr = re.sub(r'(\d+)!', r'math.factorial(\1)', expr)
    pattern = r'(\([^()]*\))!'
    while re.search(pattern, expr):
        expr = re.sub(pattern, r'math.factorial(\1)', expr)
    return expr

def preprocess(expr):
    expr = re.sub(r'(\d+(\.\d+)?)%', r'(\1/100)', expr)
    expr = expr.replace('√(', 'math.sqrt(')
    expr = expr.replace('ln(', 'math.log(')
    expr = expr.replace('log(', 'math.log10(')
    expr = expr.replace('e^(', 'math.exp(')
    expr = expr.replace('π', str(math.pi))
    expr = re.sub(r'(?<!\w)e(?!\w)', str(math.e), expr)
    expr = process_factorials(expr)

    if angle_mode == "DEG":
        expr = re.sub(r'sin\((.*?)\)', r'math.sin(math.radians(\1))', expr)
        expr = re.sub(r'cos\((.*?)\)', r'math.cos(math.radians(\1))', expr)
        expr = re.sub(r'tan\((.*?)\)', r'math.tan(math.radians(\1))', expr)
    else:
        expr = re.sub(r'sin\((.*?)\)', r'math.sin(\1)', expr)
        expr = re.sub(r'cos\((.*?)\)', r'math.cos(\1)', expr)
        expr = re.sub(r'tan\((.*?)\)', r'math.tan(\1)', expr)
    return expr

def calculate():
    try:
        expr_raw = entry.get()
        expr = preprocess(expr_raw)
        result = eval(expr)
        entry_var.set(str(result))
        add_history(expr_raw, result)
    except Exception as e:
        entry_var.set("Error")
        print("Calculation Error:", e)

def add_history(expr_shown, result):
    global history
    history.append(f"{expr_shown} = {result}")
    if len(history) > 200:
        history.pop(0)

def square():
    try:
        value = float(entry.get())
        entry_var.set(str(value ** 2))
    except:
        entry_var.set("Error")

def insert_function(func_name):
    entry.insert(tk.INSERT, func_name + "()")
    entry.icursor(entry.index(tk.INSERT) - 1)

def memory_add():
    global memory
    try:
        memory += float(entry.get())
    except:
        pass

def memory_subtract():
    global memory
    try:
        memory -= float(entry.get())
    except:
        pass

def memory_recall():
    global memory
    entry_var.set(str(memory))

def toggle_angle():
    global angle_mode
    angle_mode = "RAD" if angle_mode == "DEG" else "DEG"
    angle_button.config(text=angle_mode)

def copy_result():
    root.clipboard_clear()
    root.clipboard_append(entry.get())
    messagebox.showinfo("Copied", "Result copied to clipboard!")

def key_press(event):
    key = event.char
    if key in "0123456789+-*/().%":
        click(key)
    elif key == "\r":
        calculate()
    elif key == "\x08":
        backspace()
    elif key.lower() == 'c':
        copy_result()

# ---------------- Panels ----------------
def show_history():
    win = tk.Toplevel(root)
    win.title("History")
    win.geometry("360x480")
    win.configure(bg="#121212")

    tk.Label(win, text="Calculation History", font=("Helvetica",16,"bold"),
             bg="#121212", fg="white").pack(pady=6)

    listbox = tk.Listbox(win, font=("Helvetica",12),
                         bg="#1f1f1f", fg="white", selectbackground="#333333")
    listbox.pack(expand=True, fill="both", padx=10, pady=10)

    for h in history[::-1]:
        listbox.insert(tk.END, h)

    def reuse_selected():
        sel = listbox.curselection()
        if not sel: return
        text = listbox.get(sel[0])
        if " = " in text:
            expr = text.split(" = ", 1)[0]
            entry_var.set(expr)

    tk.Button(win, text="Use Selected", command=reuse_selected).pack(pady=6)

def show_tools():
    win = tk.Toplevel(root)
    win.title("Math Tools")
    win.geometry("440x480")

    notebook = ttk.Notebook(win)
    notebook.pack(expand=True, fill="both")

    # --- Basic Tab ---
    basic = tk.Frame(notebook, bg="white")
    tk.Label(
        basic,
        text=("Basic Calculator Operations:\n"
              " • Addition: a + b\n"
              " • Subtraction: a - b\n"
              " • Multiplication: a * b\n"
              " • Division: a / b\n"
              " • Percent: 50% => (50/100)"),
        font=("Helvetica",12), bg="white", justify="left"
    ).pack(padx=10, pady=10, anchor="w")
    notebook.add(basic, text="Basic")

    # --- Scientific Tab ---
    sci = tk.Frame(notebook, bg="white")
    tk.Label(
        sci,
        text=("Scientific Functions:\n"
              " • √(x)  Square root\n"
              " • x²   Square\n"
              " • sin(x), cos(x), tan(x)\n"
              "   (angle in DEG or RAD button on main UI)\n"
              " • ln(x) = natural log (base e)\n"
              " • log(x) = log base 10\n"
              " • e^x   Exponential\n"
              " • n! = factorial"),
        font=("Helvetica",12), bg="white", justify="left"
    ).pack(padx=10, pady=10, anchor="w")
    notebook.add(sci, text="Scientific")

    # --- Convert Tab ---
    convert = tk.Frame(notebook, bg="white")
    notebook.add(convert, text="Convert")

    tk.Label(convert, text="Type", bg="white").grid(row=0, column=0, padx=8, pady=8, sticky="w")
    conv_type = ttk.Combobox(
        convert,
        values=[
            "Currency USD→EUR","Currency EUR→USD","Currency USD→TZS","Currency TZS→USD",
            "Currency EUR→TZS","Currency TZS→EUR","Length m→ft","Length ft→m",
            "Weight kg→lb","Weight lb→kg","Temp C→F","Temp F→C"
        ],
        state="readonly", width=22
    )
    conv_type.grid(row=0, column=1, padx=8, pady=8)
    conv_type.current(0)

    tk.Label(convert, text="Value", bg="white").grid(row=1, column=0, padx=8, pady=8, sticky="w")
    inp = tk.Entry(convert)
    inp.grid(row=1, column=1, padx=8, pady=8, sticky="we")

    result_lbl = tk.Label(convert, text="Result:", font=("Helvetica",12), bg="white")
    result_lbl.grid(row=2, column=0, columnspan=2, padx=8, pady=8, sticky="w")

    USD_TO_EUR = 0.92
    EUR_TO_USD = 1.0 / USD_TO_EUR
    USD_TO_TZS = 2600.0
    TZS_TO_USD = 1.0 / USD_TO_TZS
    EUR_TO_TZS = 2800.0
    TZS_TO_EUR = 1.0 / EUR_TO_TZS

    def do_convert():
        try:
            val = float(inp.get())
            choice = conv_type.get()
            if choice == "Currency USD→EUR":
                result = f"{val:.2f} USD ≈ {val*USD_TO_EUR:.2f} EUR"
            elif choice == "Currency EUR→USD":
                result = f"{val:.2f} EUR ≈ {val*EUR_TO_USD:.2f} USD"
            elif choice == "Currency USD→TZS":
                result = f"{val:.2f} USD ≈ {val*USD_TO_TZS:.2f} TZS"
            elif choice == "Currency TZS→USD":
                result = f"{val:.2f} TZS ≈ {val*TZS_TO_USD:.2f} USD"
            elif choice == "Currency EUR→TZS":
                result = f"{val:.2f} EUR ≈ {val*EUR_TO_TZS:.2f} TZS"
            elif choice == "Currency TZS→EUR":
                result = f"{val:.2f} TZS ≈ {val*TZS_TO_EUR:.2f} EUR"
            elif choice == "Length m→ft":
                result = f"{val:.4f} m = {val*3.28084:.4f} ft"
            elif choice == "Length ft→m":
                result = f"{val:.4f} ft = {val/3.28084:.4f} m"
            elif choice == "Weight kg→lb":
                result = f"{val:.4f} kg = {val*2.20462:.4f} lb"
            elif choice == "Weight lb→kg":
                result = f"{val:.4f} lb = {val/2.20462:.4f} kg"
            elif choice == "Temp C→F":
                result = f"{val:.2f} °C = {(val*9/5)+32:.2f} °F"
            elif choice == "Temp F→C":
                result = f"{val:.2f} °F = {(val-32)*5/9:.2f} °C"
            else:
                result = "Choose a conversion type"
            result_lbl.config(text="Result: " + result)
        except:
            result_lbl.config(text="Result: invalid input")

    tk.Button(convert, text="Convert", command=do_convert).grid(row=3, column=0, columnspan=2, pady=8)

# ---------------- Main GUI ----------------
root = tk.Tk()
root.title("Scientific Calculator")
root.configure(bg="#1f1f1f")
root.geometry("700x820")
root.minsize(600, 720)

# Top bar with history button
top_bar = tk.Frame(root, bg="#2c2c2c", height=42)
top_bar.pack(fill="x")

menu_btn = tk.Button(top_bar, text="☰", font=("Arial", 16), bg="#2c2c2c", fg="white",
                     bd=0, command=show_history)
menu_btn.pack(side="left", padx=10)

# Entry
entry_var = tk.StringVar()
entry = tk.Entry(root, textvariable=entry_var, font=("Helvetica", 30), bd=0,
                 bg="#2c2c2c", fg="white", justify="right", relief="flat")
entry.pack(fill="both", ipadx=10, pady=10, padx=10)
entry.focus_set()
root.bind("<Key>", key_press)

# ---------------- Right side mode buttons ----------------
modes_frame = tk.Frame(root, bg="#1f1f1f")
modes_frame.pack(side="right", fill="y", padx=5, pady=10)

current_mode = "Basic"

def switch_mode(mode):
    global current_mode
    current_mode = mode
    update_buttons_panel()

tk.Button(modes_frame, text="B", font=("Arial",12), bg="#4a4a4a", fg="white",
          command=lambda: switch_mode("Basic")).pack(fill="x", pady=2)
tk.Button(modes_frame, text="S", font=("Arial",12), bg="#bf5af2", fg="white",
          command=lambda: switch_mode("Scientific")).pack(fill="x", pady=2)
tk.Button(modes_frame, text="C", font=("Arial",12), bg="#03a9f4", fg="white",
          command=lambda: switch_mode("Convert")).pack(fill="x", pady=2)

# ---------------- Buttons Panel ----------------
buttons_panel = tk.Frame(root, bg="#1f1f1f")
buttons_panel.pack(expand=True, fill="both")

special_functions = {
    'C': clear,'=': calculate,'x²': square,'√': lambda: insert_function('√'),
    'M+': memory_add,'M-': memory_subtract,'MR': memory_recall,
    'Back': backspace,'sin': lambda: insert_function('sin'),
    'cos': lambda: insert_function('cos'),'tan': lambda: insert_function('tan'),
    'ln': lambda: insert_function('ln'),'log': lambda: insert_function('log'),
    'π': lambda: click('π'),'e^': lambda: insert_function('e^'),
    'e': lambda: click('e'),'Copy': copy_result
}

def update_buttons_panel():
    for widget in buttons_panel.winfo_children():
        widget.destroy()

    if current_mode == "Basic":
        mode_buttons = [
            ['C','%','/','*'],
            ['7','8','9','-'],
            ['4','5','6','+'],
            ['1','2','3','='],
            ['0','.']
        ]
    elif current_mode == "Scientific":
        mode_buttons = [
            ['sin','cos','tan','ln','log','√','x²','!','π','e','e^'],
            ['7','8','9','/'],
            ['4','5','6','*'],
            ['1','2','3','-'],
            ['0','.','=','+']
        ]
    elif current_mode == "Convert":
        tk.Button(buttons_panel, text="Open Converter", font=("Helvetica", 20),
                  bg="#03a9f4", fg="white", command=show_tools).pack(expand=True, fill="both")
        return

    for row in mode_buttons:
        frame = tk.Frame(buttons_panel, bg="#1f1f1f")
        frame.pack(expand=True, fill="both")
        for btn in row:
            b = tk.Button(frame, text=btn, font=("Helvetica", 20), bg="#4a4a4a", fg="white",
                          command=lambda x=btn: click(x) if x not in special_functions else special_functions[x]())
            b.pack(side="left", expand=True, fill="both", padx=2, pady=2)

# Initialize with Basic mode
update_buttons_panel()

root.mainloop()
