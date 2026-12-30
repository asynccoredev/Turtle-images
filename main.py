import turtle
import tkinter as tk
from tkinter import filedialog
from sys import argv
import re
import random
import os
import time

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
clear - стереть рисунок
pause x - пауза x миллисекунд
var имя = значение - создать переменную (можно имя + - * значение)
rand a x - записать в a случайное число от 0 до x
proc имя a b ... end - описать процедуру с параметрами
call имя x y - выполнить процедуру с аргументами
import файл.tim - загрузить команды и процедуры из файла
repeat n ... end - повторить блок команд n раз
# - комментарий
"""
COMMANDS = {'goto', 'line', 'turnleft', 'turnright', 'circle', 'semicircle',
            'write', 'penup', 'pendown', 'speed', 'dot', 'hide', 'show',
            'pencolor', 'bgcolor', 'pensize', 'home',
            'fillcolor', 'fillon', 'filloff', 'clear', 'pause',
            'var', 'repeat', 'end', 'proc', 'call', 'import', 'rand'}
t = None
variables = {}
procedures = {}
current_dir = None
steps = 0
MAX_STEPS = 100000

class StopExecution(Exception):
    pass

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

def get_value(token):
    if token in variables:
        return variables[token]
    return int(token)

def step_guard():
    global steps
    steps += 1
    if steps > MAX_STEPS:
        report_error("Превышен лимит шагов — возможно, бесконечный цикл\n")
        raise StopExecution

def do_pause(ms):
    ms = max(0, ms)
    try:
        end = time.time() + ms / 1000
        while time.time() < end:
            root.update()
            time.sleep(0.01)
    except NameError:
        time.sleep(ms / 1000)
    except tk.TclError:
        pass

def highlight(event=None):
    editor.tag_remove('comment', '1.0', 'end')
    editor.tag_remove('keyword', '1.0', 'end')
    editor.tag_remove('number', '1.0', 'end')
    editor.tag_remove('error', '1.0', 'end')
    for i, raw in enumerate(editor.get('1.0', 'end').splitlines(), start=1):
        code = raw.split('#', 1)[0]
        if '#' in raw:
            editor.tag_add('comment', f'{i}.{raw.index("#")}', f'{i}.{len(raw)}')
        for match in re.finditer(r'\S+', code):
            word = match.group()
            if match.start() == 0:
                if word in COMMANDS:
                    editor.tag_add('keyword', f'{i}.{match.start()}', f'{i}.{match.end()}')
                else:
                    editor.tag_add('error', f'{i}.{match.start()}', f'{i}.{match.end()}')
            elif re.fullmatch(r'-?\d+', word):
                editor.tag_add('number', f'{i}.{match.start()}', f'{i}.{match.end()}')
    update_line_numbers()

def update_line_numbers():
    count = int(editor.index('end-1c').split('.')[0])
    linenumbers.config(state=tk.NORMAL)
    linenumbers.delete('1.0', 'end')
    linenumbers.insert('1.0', '\n'.join(str(i) for i in range(1, count + 1)))
    linenumbers.config(state=tk.DISABLED)
    linenumbers.yview_moveto(editor.yview()[0])

def autocomplete(event):
    insert = editor.index('insert')
    line, col = insert.split('.')
    before = editor.get(f'{line}.0', insert)
    parts = before.split()
    word = parts[-1] if parts else ''
    if not word:
        return 'break'
    matches = sorted(c for c in COMMANDS if c.startswith(word.lower()) and c != word.lower())
    if len(matches) == 1:
        editor.delete(f'{line}.{int(col) - len(word)}', insert)
        editor.insert(insert, matches[0] + ' ')
    elif len(matches) > 1:
        report_error('Возможные команды: ' + ' '.join(matches) + '\n')
    return 'break'

def on_modified(event):
    editor.edit_modified(False)
    highlight()

def collect_procs(lines):
    """Вырезает определения proc из потока строк и регистрирует их."""
    procs = {}
    rest = []
    i = 0
    while i < len(lines):
        raw = lines[i].split('#', 1)[0].strip()
        words = raw.split()
        if words and words[0] == 'proc':
            if len(words) < 2:
                report_error("proc без имени\n")
                i += 1
                continue
            name = words[1]
            params = words[2:]
            depth, j, body = 1, i + 1, []
            while j < len(lines):
                inner = lines[j].split('#', 1)[0].strip().split()
                if inner and inner[0] in ('proc', 'repeat'):
                    depth += 1
                elif inner and inner[0] == 'end':
                    depth -= 1
                    if depth == 0:
                        break
                body.append(lines[j])
                j += 1
            if depth != 0:
                report_error(f"proc {name} без end\n")
                j = len(lines)
            procs[name] = (params, body)
            i = j + 1
            continue
        rest.append(lines[i])
        i += 1
    return procs, rest

def do_import(name):
    path = name
    if current_dir and not os.path.isabs(path):
        path = os.path.join(current_dir, path)
    try:
        with open(path, encoding="utf-8") as f:
            lines = f.read().splitlines()
    except OSError:
        report_error(f"Не удалось открыть файл: {path}\n")
        return
    procs, rest = collect_procs(lines)
    procedures.update(procs)
    run_lines(rest)

def run_lines(lines):
    procs, lines = collect_procs(lines)
    procedures.update(procs)
    i = 0
    while i < len(lines):
        raw = lines[i].split('#', 1)[0].strip()
        if not raw:
            i += 1
            continue
        words = raw.split()
        step_guard()
        if words[0] == 'var':
            try:
                if len(words) < 4 or words[2] != '=':
                    raise ValueError
                name, value_words = words[1], words[3:]
                if len(value_words) == 1:
                    variables[name] = get_value(value_words[0])
                elif len(value_words) == 3 and value_words[1] in '+-*':
                    a, b = get_value(value_words[0]), get_value(value_words[2])
                    variables[name] = a + b if value_words[1] == '+' else (
                                      a - b if value_words[1] == '-' else a * b)
                else:
                    raise ValueError
            except (ValueError, tk.TclError):
                report_error(f"Некорректная команда: {raw}\n")
            i += 1
            continue
        if words[0] == 'end':
            report_error("end без repeat или proc\n")
            i += 1
            continue
        if words[0] == 'repeat':
            try:
                n = get_value(words[1])
            except (ValueError, tk.TclError):
                report_error(f"Некорректная команда: {raw}\n")
                i += 1
                continue
            depth, j, block = 1, i + 1, []
            while j < len(lines):
                inner = lines[j].split('#', 1)[0].strip().split()
                if inner and inner[0] in ('repeat', 'proc'):
                    depth += 1
                elif inner and inner[0] == 'end':
                    depth -= 1
                    if depth == 0:
                        break
                block.append(lines[j])
                j += 1
            if depth != 0:
                report_error("repeat без end\n")
                break
            try:
                for _ in range(max(0, n)):
                    run_lines(block)
            except StopExecution:
                return
            i = j + 1
            continue
        if words[0] == 'call':
            name = words[1] if len(words) > 1 else '?'
            if name not in procedures:
                report_error(f"Неизвестная процедура: {name}\n")
            else:
                params, body = procedures[name]
                args = words[2:]
                if len(args) != len(params):
                    report_error(f"Процедура {name} ожидает {len(params)} аргумент(ов)\n")
                else:
                    try:
                        values = [get_value(a) for a in args]
                    except ValueError:
                        report_error(f"Некорректный аргумент у call {name}\n")
                        i += 1
                        continue
                    saved = {p: variables.get(p) for p in params}
                    for p, v in zip(params, values):
                        variables[p] = v
                    try:
                        run_lines(body)
                    except StopExecution:
                        return
                    for p in params:
                        if saved[p] is None:
                            variables.pop(p, None)
                        else:
                            variables[p] = saved[p]
            i += 1
            continue
        if words[0] == 'import':
            if len(words) > 1:
                do_import(words[1])
            else:
                report_error("import без имени файла\n")
            i += 1
            continue
        if words[0] == 'rand':
            try:
                x = get_value(words[2])
            except (ValueError, IndexError, tk.TclError):
                report_error(f"Некорректная команда: {raw}\n")
            else:
                variables[words[1]] = random.randint(0, x)
            i += 1
            continue
        processing(raw)
        i += 1

def run_lines_safe(lines):
    global steps
    steps = 0
    variables.clear()
    procedures.clear()
    try:
        run_lines(lines)
    except StopExecution:
        pass

def run_editor():
    t.reset()
    run_lines_safe(editor.get('1.0', 'end').splitlines())
    report_error("Готово\n")

def save_file():
    name = filedialog.asksaveasfilename(title="Сохранить файл", defaultextension=".tim",
        filetypes=[("Файлы изображений turtle images", "*.tim")])
    if not name: return
    with open(name, "w", encoding="utf-8") as f:
        f.write(editor.get('1.0', 'end').strip() + "\n")

def ctrl_save(event=None):
    save_file()
    return 'break'

def ctrl_run(event=None):
    run_editor()
    return 'break'

def processing(string):
    string = string.split('#', 1)[0].strip()
    if not string:
        return
    command = string.split()
    try:
        if command[0] == 'line':
            t.forward(get_value(command[1]))
        elif command[0] == 'turnleft':
            t.left(get_value(command[1]))
        elif command[0] == 'turnright':
            t.right(get_value(command[1]))
        elif command[0] == 'goto':
            is_down = t.isdown()
            t.up()
            t.goto(get_value(command[1]), get_value(command[2]))
            if is_down:
                t.down()
        elif command[0] == 'circle':
            t.circle(get_value(command[1]))
        elif command[0] == 'semicircle':
            t.circle(get_value(command[1]), get_value(command[2]))
        elif command[0] == 'write':
            t.write(' '.join(command[1:]))
        elif command[0] == 'penup':
            t.penup()
        elif command[0] == 'pendown':
            t.pendown()
        elif command[0] == 'speed':
            t.speed(max(0, min(10, get_value(command[1]))))
        elif command[0] == 'dot':
            if len(command) > 1:
                t.dot(get_value(command[1]))
            else:
                t.dot()
        elif command[0] == 'hide':
            t.hideturtle()
        elif command[0] == 'show':
            t.showturtle()
        elif command[0] == 'pencolor':
            t.color(variables.get(command[1], command[1]))
        elif command[0] == 'bgcolor':
            screen.bgcolor(variables.get(command[1], command[1]))
        elif command[0] == 'pensize':
            t.pensize(get_value(command[1]))
        elif command[0] == 'home':
            t.home()
        elif command[0] == 'fillcolor':
            t.fillcolor(variables.get(command[1], command[1]))
        elif command[0] == 'fillon':
            t.begin_fill()
        elif command[0] == 'filloff':
            t.end_fill()
        elif command[0] == 'clear':
            t.clear()
        elif command[0] == 'pause':
            do_pause(get_value(command[1]))
        else:
            report_error(f"Неизвестная команда: {command[0]}\n")
    except (ValueError, IndexError, tk.TclError):
        report_error(f"Некорректная команда: {string.strip()}\n")

def openimg(name):
    if not name: return
    global current_dir
    with open(name, encoding="utf-8") as a:
        commands = a.read()
    editor.delete('1.0', 'end')
    editor.insert('1.0', commands)
    highlight()
    t.reset()
    current_dir = os.path.dirname(os.path.abspath(name))
    run_lines_safe(commands.splitlines())

def tk_openimg():
    name = filedialog.askopenfilename(title="Выберите файл", filetypes=[("Файлы изображений turtle images", "*.tim")])
    openimg(name)
if len(argv) > 1:
    t = turtle
    screen = turtle
    current_dir = os.path.dirname(os.path.abspath(argv[1]))
    with open(argv[1], encoding="utf-8") as f:
        run_lines_safe(f.readlines())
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
    button_save = tk.Button(buttons, text="Сохранить", command=save_file)
    button_save.pack(side=tk.LEFT, padx=(0, 5))
    button_run = tk.Button(buttons, text="Выполнить", command=run_editor)
    button_run.pack(side=tk.LEFT, padx=(0, 5))
    button_clear = tk.Button(buttons, text="Очистить", command=lambda: t.reset())
    button_clear.pack(side=tk.LEFT)

    editframe = tk.Frame(panel)
    editframe.pack(fill=tk.X, pady=(0, 5))
    linenumbers = tk.Text(editframe, width=4, bg="#f0f0f0", fg="#999999",
                          font=("Consolas", 10), state=tk.DISABLED)
    linenumbers.pack(side=tk.LEFT, fill=tk.Y)

    editor = tk.Text(editframe, height=10, wrap=tk.WORD, bg="#ffffff",
                     font=("Consolas", 10), undo=True)
    editor.pack(side=tk.LEFT, fill=tk.X, expand=True)

    edit_scroll = tk.Scrollbar(editframe, orient=tk.VERTICAL, command=editor.yview)
    edit_scroll.pack(side=tk.RIGHT, fill=tk.Y)

    def sync_scroll(first, last):
        linenumbers.yview_moveto(first)
        edit_scroll.set(first, last)
    editor.configure(yscrollcommand=sync_scroll)

    editor.tag_configure('comment', foreground='#888888')
    editor.tag_configure('keyword', foreground='#0000cc')
    editor.tag_configure('number', foreground='#008800')
    editor.tag_configure('error', foreground='#cc0000')
    editor.bind('<<Modified>>', on_modified)
    editor.bind('<Tab>', autocomplete)
    editor.bind('<Control-s>', ctrl_save)
    editor.bind('<Control-Return>', ctrl_run)
    root.bind('<Control-s>', ctrl_save)
    root.bind('<Control-Return>', ctrl_run)
    editor.insert('1.0', "# Паучок из процедур\nproc leg len ang\n  line len\n  turnleft ang\n  line len\n  turnleft 180\n  penup\n  line len\n  turnleft 180\n  pendown\n  turnleft 180 - ang\nend\nrepeat 8\n  call leg 50 45\nend\n")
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
