import math
from tkinter import *

'''
UI powstaje w funkcji create_ui(), którą wywołuje sie z __main__.
PhotoImage w testach nie będzie ładował prawdziwego pliku (łatwe do mockowania).
window.mainloop() uruchamia się tylko, gdy plik jest wykonywany bezpośrednio.
'''

PINK = "#e2979c"
RED = "#e7305b"
GREEN = "#9bdeac"
YELLOW = "#f7f5dd"
FONT_NAME = "Courier"
WORK_MIN = 0.5
SHORT_BREAK_MIN = 0.5
LONG_BREAK_MIN = 0.5
reps = 0
timer = None

# Te globalne referencje będą ustawiane przez create_ui()
window = None
canvas = None
timer_text = None
timer_label = None
check_mark = None

def reset_timer():
    window.after_cancel(timer)
    timer_label.config(text="Timer", fg=GREEN)
    canvas.itemconfig(timer_text, text=f"00:00")
    check_mark.config(text="")
    global reps
    reps = 0

def start_timer():
    global reps
    reps += 1
    work_sec = WORK_MIN * 60
    short_break_sec = SHORT_BREAK_MIN * 60
    long_break_sec = LONG_BREAK_MIN * 60
    if reps == 8:
        timer_label.config(text="Break", fg=RED)
        countdown(long_break_sec)
    elif reps % 2 == 0:
        timer_label.config(text="Break", fg=PINK)
        countdown(short_break_sec)
    else:
        timer_label.config(text="Work", fg=GREEN)
        countdown(work_sec)

def countdown(count):
    count_min = math.floor(count / 60)
    count_sec = math.floor(count % 60)
    if count_sec < 10:
        count_sec = f"0{count_sec}"
    canvas.itemconfig(timer_text, text=f"{count_min}:{count_sec}")
    if count > 0:
        global timer
        timer = window.after(1000, countdown, count - 1)
    else:
        start_timer()
        session_number = math.floor(reps / 2)
        check_mark.config(text="✔" * session_number, fg=GREEN, bg=YELLOW)

def create_ui():
    global window, canvas, timer_text, timer_label, check_mark
    window = Tk()
    window.title("Pomodoro")
    window.config(padx=100, pady=50, bg=YELLOW)

    canvas = Canvas(width=200, height=224, bg=YELLOW, highlightthickness=0)
    # w testach PhotoImage będzie zamockowane
    tomato_img = PhotoImage(file="tomato.png")
    canvas.create_image(100, 112, image=tomato_img)
    timer_text = canvas.create_text(100, 130, text="00:00", fill="white", font=(FONT_NAME, 28, "bold"))
    canvas.grid(column=1, row=1)

    timer_label = Label(text="Timer", font=(FONT_NAME, 36, "bold"), fg=GREEN, bg=YELLOW)
    timer_label.grid(column=1, row=0)

    button_start = Button(text="Start", command=start_timer)
    button_start.grid(column=0, row=2)

    button_reset = Button(text="Reset", command=reset_timer)
    button_reset.grid(column=2, row=2)

    check_mark = Label()
    check_mark.grid(column=1, row=3)
    return window  # wygodne w testach, by móc window.withdraw()

if __name__ == "__main__":
    create_ui()
    window.mainloop()
