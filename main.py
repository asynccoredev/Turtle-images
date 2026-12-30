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
penup - поднять перо
pendown - опустить перо
speed x - установить скорость в x
dot - нарисовать точку
hide - скрыть черепашку
show - показать черепашку
# - комментарий
"""
t = None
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
    string = string.split('#', 1)[0].strip()
    if not string:
        return
    command = string.split()
    try:
        if command[0] == 'line':
            a = int(command[1])
            t.forward(a)
        elif command[0] == 'turnleft':
            a = int(command[1])
            t.left(a)
        elif command[0] == 'turnright':
            a = int(command[1])
            t.right(a)
        elif command[0] == 'goto':
            is_down = t.isdown()
            x = int(command[1])
            y = int(command[2])
            t.up()
            t.goto(x, y)
            if is_down:
                t.down()
        elif command[0] == 'circle':
            a = int(command[1])
            t.circle(a)
        elif command[0] == 'semicircle':
            an = int(command[1])
            b = int(command[2])
            t.circle(an, b)
        elif command[0] == 'write':
            a = ' '.join(command[1:])
            t.write(a)
        elif command[0] == 'penup':
            t.penup()
        elif command[0] == 'pendown':
            t.pendown()
        elif command[0] == 'speed':
            t.speed(max(0, min(10, int(command[1]))))
        elif command[0] == 'dot':
            t.dot()
        elif command[0] == 'hide':
            t.hideturtle()
        elif command[0] == 'show':
            t.showturtle()
        else:
            report_error(f"Неизвестная команда: {command[0]}\n")
    except (ValueError, IndexError):
        report_error(f"Некорректная команда: {string.strip()}\n")
def openimg(name):
    if not name: return
    with open(name, encoding="utf-8") as a:
        a.readline()
        commands = a.readlines()
    t.reset()
    for command in commands: processing(command)
def tk_openimg():
    name = filedialog.askopenfilename(title="Выберите файл", filetypes=[("Файлы изображений turtle images", "*.tim")])
    openimg(name)
if len(argv) > 1:
    t = turtle
    openimg(argv[1])
    turtle.done()
else:
    root = tk.Tk()
    root.title("Turtle images")
    root.geometry("920x540")
    canvas = tk.Canvas(root, width=560, height=510, bg="white", highlightthickness=1, highlightbackground="#999")
    canvas.pack(side=tk.LEFT, padx=10, pady=10)
    panel = tk.Frame(root)
    panel.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True, padx=(0, 10), pady=10)
    button_open = tk.Button(panel, text="Открыть файл", command=tk_openimg)
    button_open.pack(fill=tk.X, pady=(0, 10))
    window_text = tk.Text(panel, wrap=tk.WORD, bg="#f5f5f5", state=tk.DISABLED)
    window_scroll = tk.Scrollbar(panel, command=window_text.yview)
    window_text.configure(yscrollcommand=window_scroll.set)
    window_text.pack(fill=tk.BOTH, expand=True)
    window_scroll.pack(side=tk.RIGHT, fill=tk.Y)
    write_to_window(window_text, COMHELP)
    screen = turtle.TurtleScreen(canvas)
    t = turtle.RawTurtle(screen)
    root.mainloop()
