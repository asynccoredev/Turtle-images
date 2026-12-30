import turtle
import tkinter as tk
from tkinter import filedialog
from sys import argv
import re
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
dot x - нарисовать точку с размером x
hide - скрыть черепашку
show - показать черепашку
pencolor x - изменить цвет пера на x
bgcolor x - изменить цвет фона на x
pensize x - установить толщину пера в x
home - переход в центр
fillcolor x - установить цвет заливки на x
fillon - начать заливку фигуры
filloff - закончить заливку фигуры
# - комментарий
"""
COMMANDS = {'goto', 'line', 'turnleft', 'turnright', 'circle', 'semicircle',
            'write', 'penup', 'pendown', 'speed', 'dot', 'hide', 'show',
            'pencolor', 'bgcolor', 'pensize', 'home',
            'fillcolor', 'fillon', 'filloff'}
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

def highlight(event=None):
    editor.tag_remove('comment', '1.0', 'end')
    editor.tag_remove('keyword', '1.0', 'end')
    editor.tag_remove('number', '1.0', 'end')
    for i, raw in enumerate(editor.get('1.0', 'end').splitlines(), start=1):
        code = raw.split('#', 1)[0]
        if '#' in raw:
            editor.tag_add('comment', f'{i}.{raw.index("#")}', f'{i}.{len(raw)}')
        for match in re.finditer(r'\S+', code):
            word = match.group()
            if match.start() == 0 and word in COMMANDS:
                editor.tag_add('keyword', f'{i}.{match.start()}', f'{i}.{match.end()}')
            elif re.fullmatch(r'-?\d+', word):
                editor.tag_add('number', f'{i}.{match.start()}', f'{i}.{match.end()}')

def on_modified(event):
    editor.edit_modified(False)
    highlight()

def run_editor():
    t.reset()
    for line in editor.get('1.0', 'end').splitlines():
        processing(line)
    report_error("Готово\n")

def save_file():
    name = filedialog.asksaveasfilename(title="Сохранить файл", defaultextension=".tim",
        filetypes=[("Файлы изображений turtle images", "*.tim")])
    if not name: return
    with open(name, "w", encoding="utf-8") as f:
        f.write(editor.get('1.0', 'end').strip() + "\n")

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
            if len(command) > 1:
                t.dot(int(command[1]))
            else:
                t.dot()
        elif command[0] == 'hide':
            t.hideturtle()
        elif command[0] == 'show':
            t.showturtle()
        elif command[0] == 'pencolor':
            t.color(command[1])
        elif command[0] == 'bgcolor':
            screen.bgcolor(command[1])
        elif command[0] == 'pensize':
            t.pensize(int(command[1]))
        elif command[0] == 'home':
            t.home()
        elif command[0] == 'fillcolor':
            t.fillcolor(command[1])
        elif command[0] == 'fillon':
            t.begin_fill()
        elif command[0] == 'filloff':
            t.end_fill()
        else:
            report_error(f"Неизвестная команда: {command[0]}\n")
    except (ValueError, IndexError, tk.TclError):
        report_error(f"Некорректная команда: {string.strip()}\n")
def openimg(name):
    if not name: return
    with open(name, encoding="utf-8") as a:
        commands = a.read()
    editor.delete('1.0', 'end')
    editor.insert('1.0', commands)
    highlight()
    t.reset()
    for line in commands.splitlines():
        processing(line)

def tk_openimg():
    name = filedialog.askopenfilename(title="Выберите файл", filetypes=[("Файлы изображений turtle images", "*.tim")])
    openimg(name)
if len(argv) > 1:
    t = turtle
    screen = turtle
    with open(argv[1], encoding="utf-8") as f:
        for line in f:
            processing(line)
    turtle.done()
else:
    root = tk.Tk()
    root.title("Turtle images")
    root.geometry("920x640")
    canvas = tk.Canvas(root, width=560, height=610, bg="white", highlightthickness=1, highlightbackground="#999")
    canvas.pack(side=tk.LEFT, padx=10, pady=10)
    panel = tk.Frame(root)
    panel.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True, padx=(0, 10), pady=10)

    buttons = tk.Frame(panel)
    buttons.pack(fill=tk.X, pady=(0, 5))
    button_open = tk.Button(buttons, text="Открыть файл", command=tk_openimg)
    button_open.pack(side=tk.LEFT, padx=(0, 5))
    button_run = tk.Button(buttons, text="Выполнить", command=run_editor)
    button_run.pack(side=tk.LEFT, padx=(0, 5))
    button_save = tk.Button(buttons, text="Сохранить", command=save_file)
    button_save.pack(side=tk.LEFT, padx=(0, 5))
    button_clear = tk.Button(buttons, text="Очистить", command=lambda: t.reset())
    button_clear.pack(side=tk.LEFT)

    editor = tk.Text(panel, height=10, wrap=tk.WORD, bg="#ffffff",
                     font=("Consolas", 10), undo=True)
    editor.pack(fill=tk.X, pady=(0, 5))
    editor.tag_configure('comment', foreground='#888888')
    editor.tag_configure('keyword', foreground='#0000cc')
    editor.tag_configure('number', foreground='#008800')
    editor.bind('<<Modified>>', on_modified)
    editor.insert('1.0', "# Пишите команды здесь и нажимайте Выполнить\nline 100\n")
    editor.edit_modified(True)

    window_text = tk.Text(panel, wrap=tk.WORD, bg="#f5f5f5", state=tk.DISABLED)
    window_scroll = tk.Scrollbar(panel, command=window_text.yview)
    window_text.configure(yscrollcommand=window_scroll.set)
    window_text.pack(fill=tk.BOTH, expand=True)
    window_scroll.pack(side=tk.RIGHT, fill=tk.Y)
    write_to_window(window_text, COMHELP)

    screen = turtle.TurtleScreen(canvas)
    t = turtle.RawTurtle(screen)
    t.speed(0)
    root.mainloop()
