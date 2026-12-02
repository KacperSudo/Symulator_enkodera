"""Aplikacja: Symulator enkodera (Tang Nano 9K).  Uruchom:  python -m app.encoder_gui"""
import tkinter as tk
from tkinter import ttk, messagebox
import params as P
from app.encoder_link import EncoderLink, VIRTUAL


def list_ports():
    try:
        from serial.tools import list_ports as lp
        return [p.device for p in lp.comports()]
    except ImportError:
        return []


class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Symulator enkodera – Tang Nano 9K")
        self.resizable(False, False)
        self.link = None
        self.running = False
        pad = dict(padx=6, pady=3)

        f = ttk.LabelFrame(self, text="Połączenie")
        f.grid(row=0, column=0, sticky="ew", **pad)
        self.port = ttk.Combobox(f, width=22, values=[VIRTUAL] + list_ports())
        self.port.set(VIRTUAL)
        self.port.grid(row=0, column=0, **pad)
        self.btn_conn = ttk.Button(f, text="Połącz", command=self.connect)
        self.btn_conn.grid(row=0, column=1, **pad)
        self.lbl_conn = ttk.Label(f, text="rozłączony", foreground="gray")
        self.lbl_conn.grid(row=0, column=2, **pad)

        g = ttk.LabelFrame(self, text="Ustawienia")
        g.grid(row=1, column=0, sticky="ew", **pad)
        self.ppr = tk.StringVar(value="1024")
        self.rpm = tk.StringVar(value="1500")
        self.reverse = tk.BooleanVar(value=False)
        self.nco = tk.BooleanVar(value=True)
        ttk.Label(g, text="Impulsy na obrót (PPR):").grid(row=0, column=0, sticky="w", **pad)
        ttk.Entry(g, textvariable=self.ppr, width=10).grid(row=0, column=1, **pad)
        ttk.Label(g, text="Prędkość [obr/min]:").grid(row=1, column=0, sticky="w", **pad)
        ttk.Entry(g, textvariable=self.rpm, width=10).grid(row=1, column=1, **pad)
        ttk.Checkbutton(g, text="Kierunek wstecz (B wyprzedza A)", variable=self.reverse).grid(
            row=2, column=0, columnspan=2, sticky="w", **pad)
        ttk.Radiobutton(g, text="Wariant 0 – dzielnik", variable=self.nco, value=False).grid(
            row=3, column=0, sticky="w", **pad)
        ttk.Radiobutton(g, text="NCO – akumulator fazy", variable=self.nco, value=True).grid(
            row=3, column=1, sticky="w", **pad)

        b = ttk.Frame(self)
        b.grid(row=2, column=0, sticky="ew", **pad)
        ttk.Button(b, text="Start / zastosuj", command=lambda: self.apply(True)).grid(row=0, column=0, **pad)
        ttk.Button(b, text="Stop", command=lambda: self.apply(False)).grid(row=0, column=1, **pad)
        ttk.Button(b, text="Zeruj pozycję", command=self.clear).grid(row=0, column=2, **pad)

        s = ttk.LabelFrame(self, text="Stan")
        s.grid(row=3, column=0, sticky="ew", **pad)
        self.lbl_real = ttk.Label(s, text="Rzeczywista prędkość: –")
        self.lbl_real.grid(row=0, column=0, sticky="w", **pad)
        self.lbl_freq = ttk.Label(s, text="Częstotliwość A: –")
        self.lbl_freq.grid(row=1, column=0, sticky="w", **pad)
        self.lbl_pos = ttk.Label(s, text="Pozycja: –", font=("TkDefaultFont", 12, "bold"))
        self.lbl_pos.grid(row=2, column=0, sticky="w", **pad)

        self.after(200, self.poll)

    def connect(self):
        try:
            if self.link:
                self.link.close()
            self.link = EncoderLink(self.port.get())
            if not self.link.identify():
                raise ValueError("urządzenie nie odpowiada jako symulator enkodera")
            self.lbl_conn.config(text="połączony", foreground="green")
        except Exception as e:
            self.link = None
            self.lbl_conn.config(text="błąd", foreground="red")
            messagebox.showerror("Połączenie", str(e))

    def ctrl_bits(self):
        return (P.CTRL_EN if self.running else 0) | (P.CTRL_DIR if self.reverse.get() else 0) | \
               (P.CTRL_MODE if self.nco.get() else 0)

    def apply(self, run):
        if not self.link:
            return messagebox.showwarning("Brak połączenia", "Najpierw połącz z płytką.")
        try:
            ppr, rpm = int(self.ppr.get()), float(self.rpm.get())
            if not 1 <= ppr <= 0xFFFFFF or rpm < 0:
                raise ValueError("PPR 1…16777215, prędkość ≥ 0")
            word, real = self.link.configure(rpm, ppr, self.reverse.get(), self.nco.get(), run)
            self.running = run
            err = (real - rpm) / rpm * 100 if rpm else 0.0
            self.lbl_real.config(text=f"Rzeczywista prędkość: {real:.4f} obr/min  (błąd {err:+.4f} %, FREQ = {word})")
            self.lbl_freq.config(text=f"Częstotliwość A: {real * ppr / 60:.3f} Hz")
        except Exception as e:
            messagebox.showerror("Błąd", str(e))

    def clear(self):
        if self.link:
            self.link.clear_position(self.ctrl_bits())

    def poll(self):
        if self.link:
            try:
                p = self.link.position()
                ppr = max(1, int(self.ppr.get() or 1))
                self.lbl_pos.config(text=f"Pozycja: {p} kroków  =  {p / (4 * ppr):.3f} obr.")
            except Exception:
                self.lbl_pos.config(text="Pozycja: brak odpowiedzi")
        self.after(200, self.poll)


if __name__ == "__main__":
    App().mainloop()
