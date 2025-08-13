import tkinter as tk
from tkinter import messagebox, simpledialog, filedialog
import random
import os
import string
import glob

ROWS = 6
COLS = 5
FONT = ("Helvetica", 28, "bold")

BG = "#ffffff"
TILE_EMPTY_BG = "#ffffff"
TILE_BORDER = "#d0d0d0"
COLOR_GREEN = "#6aaa64"
COLOR_YELLOW = "#c9b458"
COLOR_GRAY = "#787c7e"
KEY_BG = "#e6e6e6"
TEXT_COLOR = "#000000"

MAGIC = b"PWDL"  

DEFAULT_SOLUTIONS = [
    "APPLE", "GAMES", "MEMES", "OCEAN", "PLANT", "LIGHT", "BRAVE", "CANDY", "HOUSE", "RIVER",
    "MOUSE", "WATER", "BRAIN", "SMILE", "STONE", "MUSIC", "CLOUD", "WORLD", "STARS", "DREAM",
    "HEART", "NIGHT", "BEACH", "EARTH", "FIRES", "LEMON", "GRAPE", "CHAIR", "TABLE", "BOOKS",
    "TREES", "BIRDS", "TRAIN", "PLANE", "MONEY", "SWORD", "SHIPS", "BREAD", "HONEY", "CLOCK",
    "SHELL", "PAPER", "CROWN", "MAGIC", "FIELD", "RINGS", "POWER", "QUEEN", "HAPPY", "LUCKY",
    "VIRUS", "TOAST", "FISHY", "FLOOD", "BLAST", "STORM", "GLASS", "PRIDE", "WAVES", "BLACK",
    "WHITE", "GREEN", "BROWN", "PEARL", "METAL", "FLAME", "RIDER", "NOBLE", "FROST", "GIANT",
    "ROBOT", "FAITH", "MANGO", "PEACH", "BERRY", "MINTS", "COLDY", "LEAFY", "SWEET", "SALTY"
]

def encode_word_to_file(word: str, filepath: str):
    word = word.upper()
    assert len(word) == 5 and word.isalpha()
    key = random.randint(1, 255)
    data = bytes([ord(ch) ^ key for ch in word])
    with open(filepath, "wb") as f:
        f.write(MAGIC)
        f.write(bytes([key]))
        f.write(data)


def decode_word_from_file(filepath: str):
    try:
        with open(filepath, "rb") as f:
            hdr = f.read(4)
            if hdr != MAGIC:
                return None
            key_b = f.read(1)
            if not key_b:
                return None
            key = key_b[0]
            data = f.read()
            if len(data) < 5:
                return None
            letters = [chr(b ^ key) for b in data[:5]]
            word = "".join(letters)
            if len(word) == 5 and word.isalpha():
                return word.upper()
    except Exception:
        return None
    return None


def next_wordle_filename(directory: str):
    pattern = os.path.join(directory, "wordle_*.pw")
    existing = glob.glob(pattern)
    max_index = 0
    for p in existing:
        base = os.path.basename(p)
        try:
            idx = int(base.split("_")[1].split(".")[0])
            if idx > max_index:
                max_index = idx
        except Exception:
            continue
    return os.path.join(directory, f"wordle_{max_index + 1}.pw")


def evaluate_guess(guess: str, solution: str):
    guess = guess.upper()
    sol = solution.upper()
    res = ["gray"] * COLS
    sol_counts = {}
    for i in range(COLS):
        if guess[i] == sol[i]:
            res[i] = "green"
        else:
            sol_counts[sol[i]] = sol_counts.get(sol[i], 0) + 1
    for i in range(COLS):
        if res[i] == "green":
            continue
        if guess[i] in sol_counts and sol_counts[guess[i]] > 0:
            res[i] = "yellow"
            sol_counts[guess[i]] -= 1
        else:
            res[i] = "gray"
    return res

class WordleGame(tk.Toplevel):
    def __init__(self, master, solution):
        super().__init__(master)
        self.title("Wordle — игра")
        self.configure(bg=BG)
        self.solution = solution.upper()
        self.current_row = 0
        self.current_col = 0
        self.guesses = [[""] * COLS for _ in range(ROWS)]
        self.labels = [[None] * COLS for _ in range(ROWS)]
        self.kb_buttons = {}
        self.key_state = {}
        self.build_ui()
        self.bind("<Key>", self.on_keypress)

    def build_ui(self):
        frame = tk.Frame(self, bg=BG)
        frame.pack(padx=20, pady=10)

        for r in range(ROWS):
            for c in range(COLS):
                lbl = tk.Label(frame, text="", width=4, height=2, font=FONT,
                               bg=TILE_EMPTY_BG, fg=TEXT_COLOR, bd=2, relief="solid")
                lbl.grid(row=r, column=c, padx=6, pady=6)
                lbl.config(highlightbackground=TILE_BORDER)
                self.labels[r][c] = lbl

        kb_frame = tk.Frame(self, bg=BG)
        kb_frame.pack(pady=(6, 12))

        rows = ["QWERTYUIOP", "ASDFGHJKL", "ZXCVBNM"]
        for i, row_keys in enumerate(rows):
            rowf = tk.Frame(kb_frame, bg=BG)
            rowf.pack(pady=3)
            if i == 2:
                btn_enter = tk.Button(rowf, text="ENTER", width=6, height=2,
                                      command=self.on_enter, bg=KEY_BG)
                btn_enter.pack(side="left", padx=4)
            for ch in row_keys:
                b = tk.Button(rowf, text=ch, width=4, height=2,
                              command=lambda ch=ch: self.on_letter(ch),
                              bg=KEY_BG)
                b.pack(side="left", padx=4)
                self.kb_buttons[ch] = b
                self.key_state[ch] = None
            if i == 2:
                btn_back = tk.Button(rowf, text="⌫", width=6, height=2,
                                     command=self.on_backspace, bg=KEY_BG)
                btn_back.pack(side="left", padx=4)

    def on_letter(self, ch):
        if self.current_row >= ROWS:
            return
        if self.current_col < COLS:
            ch = ch.upper()
            self.guesses[self.current_row][self.current_col] = ch
            lbl = self.labels[self.current_row][self.current_col]
            lbl.config(text=ch)
            self.current_col += 1

    def on_backspace(self):
        if self.current_row >= ROWS:
            return
        if self.current_col > 0:
            self.current_col -= 1
            self.guesses[self.current_row][self.current_col] = ""
            lbl = self.labels[self.current_row][self.current_col]
            lbl.config(text="")

    def on_enter(self):
        if self.current_row >= ROWS:
            return
        if self.current_col != COLS:
            messagebox.showinfo("Info", "Введите 5 букв")
            return
        guess = "".join(self.guesses[self.current_row]).upper()
        if not guess.isalpha() or len(guess) != 5:
            messagebox.showinfo("Info", "Неправильный ввод")
            return

        evaluation = evaluate_guess(guess, self.solution)
        for i, col in enumerate(evaluation):
            lbl = self.labels[self.current_row][i]
            if col == "green":
                lbl.config(bg=COLOR_GREEN, fg="#ffffff")
            elif col == "yellow":
                lbl.config(bg=COLOR_YELLOW, fg="#ffffff")
            else:
                lbl.config(bg=COLOR_GRAY, fg="#ffffff")
        self.update_keyboard(guess, evaluation)

        if all(c == "green" for c in evaluation):
            messagebox.showinfo("Победа!", f"Вы угадали слово {self.solution}!")
            self.current_row = ROWS
            return

        self.current_row += 1
        self.current_col = 0

        if self.current_row == ROWS:
            messagebox.showinfo("Окончено", f"Вы не угадали. Слово было: {self.solution}")

    def update_keyboard(self, guess, evaluation):
        priority = {"green": 3, "yellow": 2, "gray": 1, None: 0}
        for ch, ev in zip(guess, evaluation):
            prev = self.key_state.get(ch)
            if prev is None or priority[ev] > priority.get(prev, 0):
                self.key_state[ch] = ev
                btn = self.kb_buttons.get(ch)
                if not btn:
                    continue
                if ev == "green":
                    btn.config(bg=COLOR_GREEN, fg="#ffffff")
                elif ev == "yellow":
                    btn.config(bg=COLOR_YELLOW, fg="#ffffff")
                elif ev == "gray":
                    btn.config(bg=COLOR_GRAY, fg="#ffffff")

    def on_keypress(self, event):
        key = event.keysym.upper()
        if key == "RETURN":
            self.on_enter()
        elif key == "BACKSPACE":
            self.on_backspace()
        elif len(key) == 1 and key in string.ascii_uppercase:
            if key in self.kb_buttons:
                self.on_letter(key)


class MainApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Wordle Creator / Player")
        self.configure(bg=BG)
        self.geometry("420x285")
        self.build_ui()

    def build_ui(self):
        title = tk.Label(self, text="PyWordle — создать / открыть", font=("Helvetica", 18, "bold"), bg=BG)
        title.pack(pady=(20, 10))

        btn_create = tk.Button(self, text="Создать PyWordle", width=25, height=2, command=self.create_wordle)
        btn_create.pack(pady=8)

        btn_open = tk.Button(self, text="Открыть PyWordle (.pw)", width=25, height=2, command=self.open_wordle)
        btn_open.pack(pady=8)

        btn_play_random = tk.Button(self, text="Играть (случайное слово)", width=25, height=2, command=self.play_random)
        btn_play_random.pack(pady=8)

        note = tk.Label(self, text="посмотрите лицензию для получения\nрепозитория",
                        bg=BG, font=("Helvetica", 9))
        note.pack(pady=(10,0))

    def script_dir(self):
        return os.path.dirname(os.path.abspath(__file__))

    def create_wordle(self):
        word = simpledialog.askstring("Создать Wordle", "Введите загаданное слово (5 букв):", parent=self)
        if not word:
            return
        word = word.strip().upper()
        if len(word) != 5 or not word.isalpha():
            messagebox.showerror("Ошибка", "Слово должно быть из 5 букв (только A-Z).")
            return

        try:
            suggested = os.path.basename(next_wordle_filename("C:\\"))  
        except Exception:
            suggested = "wordle_1.pw"

        path = filedialog.asksaveasfilename(
            title="Сохранить Wordle как (.pw)",
            initialdir="C:\\",
            initialfile=suggested,
            defaultextension=".pw",
            filetypes=[("PyWordle file", "*.pw"), ("All files", "*.*")]
        )
        if not path:
            return

        try:
            encode_word_to_file(word, path)
            messagebox.showinfo("Сохранено", f"Wordle сохранён: {os.path.basename(path)}\nФайл в {os.path.dirname(path)}")
        except Exception as e:
            messagebox.showerror("Ошибка", f"Не удалось сохранить файл:\n{e}")

    def open_wordle(self):
        path = filedialog.askopenfilename(
            title="Открыть Wordle (.pw)",
            initialdir="C:\\",
            filetypes=[("Wordle files", "*.pw"), ("All files", "*.*")]
        )
        if not path:
            return
        word = decode_word_from_file(path)
        if not word:
            messagebox.showerror("Ошибка", "Файл не верный или повреждён.")
            return
        game = WordleGame(self, word)
        game.grab_set()

    def play_random(self):
        sol = random.choice(DEFAULT_SOLUTIONS)
        game = WordleGame(self, sol)
        game.grab_set()


if __name__ == "__main__":
    app = MainApp()
    app.mainloop()
