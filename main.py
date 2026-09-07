from _ast import Lambda
from tkinter import *
import pandas
from tkinter import messagebox
import random
import json
import csv
from gtts import gTTS
from io import BytesIO
import pygame
from PyQt5 import QtWidgets  # or PySide

pygame.init()
pygame.mixer.init()
indexing = -1

try:
    data = pandas.read_csv("./data/word_to_learn.csv")
except:
    data = pandas.read_csv("./data/final-eng-ita.csv")

data_dic = data.to_dict(orient="records")
selection = random.sample(data_dic, 30)
counter_ok = 0
counter_errate = 0
idler = ""
list_dict_toremove = []

CARDS_TO_GUESS = 20
TIMETOGUESS = 7
BACKGROUND_COLOR = "#B1DDC6"
window = Tk()
window.title("Flashcard Vocabolario Inlese / Italiano - Irma's Signature Special Version")
window.config(padx=50, pady=50, bg=BACKGROUND_COLOR)


def picknext():
    global indexing, idler
    if indexing < (CARDS_TO_GUESS - 1):
        indexing += 1
        button_check.config(state="normal")
        button_ok.config(state="disabled")
        button_fail.config(state="disabled")
        pick = selection[indexing]
        canvas.itemconfig(canvas_image, image=eng_image)
        canvas.itemconfig(card_title, text="", fill="black")
        canvas.itemconfig(card_word, text=pick["English"], fill="black")
        idler = timer()

    else:
        clicker()


def flipcard():
    global indexing, idler
    pick = selection[indexing]
    button_check.config(state="disabled")
    button_ok.config(state="normal")
    button_fail.config(state="normal")
    canvas.itemconfig(canvas_image, image=ita_image)
    canvas.itemconfig(card_title, text=pick["English"], fill="white")
    canvas.itemconfig(card_word, text=pick["Italiano"], fill="white")
    window.after_cancel(idler)


def timer():
    ident = window.after(1000 * TIMETOGUESS, flipcard)
    return ident


def increase_ok():
    global counter_ok, indexing, list_dict_toremove
    if indexing != -1:
        counter_ok += 1
        label_okcount.config(text=(str(counter_ok)))
        list_dict_toremove.append(selection[indexing])
    picknext()


def savestate_list():
    global data_dic
    newd_f = pandas.DataFrame(data_dic)
    newd_f.to_csv("./data/word_to_learn.csv", index=False)


def word_remover():
    global data_dic, selection, list_dict_toremove
    for words in list_dict_toremove:
        data_dic.remove(words)


def increase_fail():
    global counter_errate
    picknext()
    counter_errate += 1
    label_errcount.config(text=(str(counter_errate)))


def object_click_event(event):
    if indexing >= 0:
        speak(selection[indexing]["English"])


def speak(text, language='en'):
    mp3_fo = BytesIO()
    tts = gTTS(text, lang=language, slow=True)
    tts.write_to_fp(mp3_fo)
    mp3_fo.seek(0)
    sound = pygame.mixer.Sound(mp3_fo)
    sound.play()


def choice(arg):
    global counter_ok, counter_errate, list_dict_toremove, selection, indexing, data, data_dic
    pop.destroy()
    if arg == "Replay":
        indexing = -1
        counter_ok = 0
        counter_errate = 0
        label_okcount.config(text=(str(counter_ok)))
        label_errcount.config(text=(str(counter_errate)))
        list_dict_toremove.clear()
        random.shuffle(selection)
        picknext()

    elif arg == "End":
        word_remover()
        savestate_list()
        window.destroy()

    elif arg == "Restart":
        word_remover()
        savestate_list()
        indexing = -1
        counter_ok = 0
        counter_errate = 0
        label_okcount.config(text=(str(counter_ok)))
        label_errcount.config(text=(str(counter_errate)))
        list_dict_toremove.clear()
        data = pandas.read_csv("./data/word_to_learn.csv")
        data_dic = data.to_dict(orient="records")
        selection = random.sample(data_dic, 30)
        picknext()


def on_closing():
    if messagebox.askokcancel("Quit", "Vuoi uscire? Nessun progresso sarà salvato"):
        pop.destroy()
        window.destroy()


def on_closing_main():
    if messagebox.askokcancel("Quit", "Vuoi uscire? Nessun progresso sarà salvato"):
        window.destroy()


def center(toplevel):
    toplevel.update_idletasks()

    # PyQt way to find the screen resolution
    app = QtWidgets.QApplication([])
    screen_width = app.desktop().screenGeometry().width()
    screen_height = app.desktop().screenGeometry().height()

    size = tuple(int(_) for _ in toplevel.geometry().split('+')[0].split('x'))
    x = screen_width / 2 - size[0] / 2
    y = screen_height / 2 - size[1] / 2

    toplevel.geometry("+%d+%d" % (x, y))


def clicker():
    global pop, counter_ok
    pop = Toplevel(window)
    center(pop)
    pop.title("Fine Partita!")
    pop.geometry("600x475")
    pop.config(bg=BACKGROUND_COLOR)

    pop_label_score_letter = Label(
        pop,
        text=f"Percentuale di successo: \n",
        font=("comic", 20, "italic"),
        bg=BACKGROUND_COLOR,
        fg="black",
    )
    pop_label_score_letter.pack()

    pop_label_score = Label(
        pop,
        text=f"{round(counter_ok * 100 / CARDS_TO_GUESS)} %",
        font=("comic", 30, "bold"),
        bg="violet",
        fg="white",
    )
    pop_label_score.pack()

    pop_label = Label(pop, text="Cosa vuoi fare ora?", font=("arial", 20, "italic"), bg=BACKGROUND_COLOR, fg="black")
    pop_label.pack(pady=25)

    my_frame = Frame(pop, bg=BACKGROUND_COLOR)
    my_frame.pack(pady=5)

    yes = Button(
        my_frame,
        width=35,
        height=2,
        text="Termina l'apprendimento",
        font=("arial", 15, "italic"),
        command=lambda: choice("End"),
        bg="orange",
    )
    
    
    no = Button(
        my_frame,
        width=35,
        height=2,
        text="Ricomincia con un nuovo set di parole",
        font=("arial", 15, "italic"),
        command=lambda: choice("Restart"),
        bg="orange",
    )
    
    
    replay = Button(my_frame, width=35, height=2, text="Prova a migliorare con lo stesso set di parole",
                    font=("arial", 15, "italic"), command=lambda: choice("Replay"), bg="orange")
    yes.grid(row=1, column=0, columnspan=1, pady=7)
    no.grid(row=2, column=0, columnspan=1, pady=7)
    replay.grid(row=3, column=0, columnspan=1, pady=7)

    pop.protocol("WM_DELETE_WINDOW", on_closing)


# ------------------------------------------------------------------------------------


canvas = Canvas(width=1000, height=526, bg=BACKGROUND_COLOR, highlightthickness=0)
eng_image = PhotoImage(file="images/card_front.png")
ita_image = PhotoImage(file="images/card_back.png")
canvas_image = canvas.create_image(500, 263, image=eng_image)
canvas.grid(column=1, row=0, columnspan=3, rowspan=2)

# Texts
card_title = canvas.create_text(500, 150, text="Pronti per cominciare!", font=("arial", 40, "italic"), tags="kor1")
canvas.bind('<Button-1>', object_click_event)

# label_website.config(text="This is new text")
card_word = canvas.create_text(500, 263, text="Premi il tasto verde", font=("arial", 60, "bold"))
# label_user.config(text="This is new text")

# Labels
star_image = PhotoImage(file="images/star3.png")
poo_image = PhotoImage(file="images/poo2.png")

label_indovinate = Label(image=star_image, highlightthickness=0, border=False, highlightcolor=BACKGROUND_COLOR)
label_indovinate.grid(column=0, row=0)

label_errate = Label(image=poo_image, highlightthickness=0, border=False, highlightcolor=BACKGROUND_COLOR)
label_errate.grid(column=4, row=0)

label_errcount = Label(text="0", font=("comics", 50, "bold"), fg="brown", bg=BACKGROUND_COLOR)
label_errcount.grid(column=4, row=0, pady=20, sticky="N")

label_okcount = Label(text="0", font=("comics", 50, "bold"), fg="yellow", bg=BACKGROUND_COLOR)
label_okcount.grid(column=0, row=0, pady=20, sticky="N")

# Buttons
right = PhotoImage(file="images/right.png")
button_ok = Button(command=increase_ok, image=right, state="normal", highlightthickness=0)
button_ok.grid(column=3, row=3)

wrong = PhotoImage(file="images/wrong.png")
button_fail = Button(command=increase_fail, image=wrong, state="disabled", highlightthickness=0)
button_fail.grid(column=1, row=3)

trans = PhotoImage(file="images/trans.png")
button_check = Button(command=flipcard, image=trans, state="disabled", highlightthickness=0)
button_check.grid(column=2, row=3)

window.protocol("WM_DELETE_WINDOW", on_closing_main)
window.mainloop()
