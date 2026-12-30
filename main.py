import turtle
import tkinter as tk
from tkinter import filedialog
from sys import argv
COMHELP = """
goto x y - переход в точку по координатам x y
line x - провести линию вперёд на x шагов
turnleft x - поворот налево на x градусов
turnright x - поворот направо на x градусов
circle x - круг с радиусом x
semicircle x y - дуга с радиусом x и углом y
write x - вывод строки x
# - комментарий (в начале строки)
"""
def report_error(message):
    try:
        write_to_window(window_text, message)
    except NameError:
        print(message)

def write_to_window(text_widget, message):
    text_widget.config(state=tk.NORMAL)
    text_widget.insert(tk.END, message)
    text_widget.see(tk.END)
    text_widget.config(state=tk.DISABLED)

def processing(string):
    string = string.split('#', 1)[0]
    if not string:
        return
    command = string.split()
    try:
        if command[0] == 'line':
            a = int(command[1])
            turtle.forward(a)
        elif command[0] == 'turnleft':
            a = int(command[1])
            turtle.left(a)
        elif command[0] == 'turnright':
            a = int(command[1])
            turtle.right(a)
        elif command[0] == 'goto':
            x = int(command[1])
            y = int(command[2])
            turtle.up()
            turtle.goto(x, y)
            turtle.down()
        elif command[0] == 'circle':
            a = int(command[1])
            turtle.circle(a)
        elif command[0] == 'semicircle':
            an = int(command[1])
            b = int(command[2])
            turtle.circle(an, b)
        elif command[0] == 'write':
            a = ' '.join(command[1:])
            turtle.write(a)
        else:
            report_error(f"Неизвестная команда: {command[0]}\n")
    except (ValueError, IndexError):
        report_error(f"Некорректная команда: {string.strip()}\n")
def openimg(name):
    if not name: return
    with open(name, encoding="utf-8") as a:
        a.readline()
        commands = a.readlines()
    for command in commands: processing(command)
def tk_openimg():
    name = filedialog.askopenfilename(title="Выберите файл", filetypes=[("Файлы изображений turtle images", "*.tim")])
    openimg(name)
if len(argv) > 1:
    openimg(argv[1])
    turtle.done()
else:
    root = tk.Tk()
    root.title("Turtle images")
    root.geometry("400x250")
    button_open = tk.Button(root, text="Открыть файл", command=tk_openimg)
    button_open.pack(padx=(0, 10), pady=(10, 10))
    window_text = tk.Text(root, height=15, width=60, wrap=tk.WORD, bg="#f5f5f5", state=tk.DISABLED)
    window_scroll = tk.Scrollbar(root, command=window_text.yview)
    window_text.configure(yscrollcommand=window_scroll.set)
    window_text.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)
    window_scroll.pack(side=tk.RIGHT, fill=tk.Y, pady=5)
    write_to_window(window_text, COMHELP)
    root.mainloop()
