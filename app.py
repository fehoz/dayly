"""dayly - date difference and date arithmetic."""
import datetime as dt
import json
import os
import tkinter as tk
from tkinter import ttk

NAME = "dayly"
FORMATS = ("%Y-%m-%d", "%d/%m/%Y", "%d.%m.%Y", "%d %b %Y", "%b %d %Y", "%B %d %Y", "%d %B %Y")


def config_dir():
    if os.name == "nt":
        base = os.environ.get("APPDATA") or os.path.expanduser("~")
    else:
        base = os.path.join(os.path.expanduser("~"), ".config")
    path = os.path.join(base, NAME)
    os.makedirs(path, exist_ok=True)
    return path


def parse_date(text):
    t = text.strip().replace(",", "")
    if t.lower() in ("today", "now", ""):
        return dt.date.today() if t else None
    for f in FORMATS:
        try:
            return dt.datetime.strptime(t, f).date()
        except ValueError:
            continue
    return None


def workdays_between(a, b):
    """Monday-Friday days from a up to but not including b (a <= b)."""
    full, extra = divmod((b - a).days, 7)
    count = full * 5
    for i in range(extra):
        if (a + dt.timedelta(days=full * 7 + i)).weekday() < 5:
            count += 1
    return count


def add_months(d, k):
    """Shift d by k months, clamping the day to the end of the target month."""
    y, m = divmod(d.year * 12 + d.month - 1 + k, 12)
    y, m = y, m + 1
    nxt = dt.date(y + (m == 12), m % 12 + 1, 1)
    last = (nxt - dt.timedelta(days=1)).day
    return dt.date(y, m, min(d.day, last))


def months_days(a, b):
    """Calendar breakdown (years, months, days) from a to b, a <= b."""
    k = (b.year - a.year) * 12 + b.month - a.month
    while k > 0 and add_months(a, k) > b:
        k -= 1
    return k // 12, k % 12, (b - add_months(a, k)).days


class DaylyApp:
    def __init__(self, root):
        self.root = root
        self.path = os.path.join(config_dir(), "state.json")
        st = self.load()
        root.title("dayly")
        root.minsize(480, 420)
        today = dt.date.today().isoformat()
        self.a = tk.StringVar(value=st.get("a", today))
        self.b = tk.StringVar(value=st.get("b", today))
        self.inclusive = tk.BooleanVar(value=st.get("inclusive", False))
        self.base = tk.StringVar(value=st.get("base", today))
        self.n = tk.StringVar(value=st.get("n", "30"))
        self.diff_out = tk.StringVar()
        self.add_out = tk.StringVar()
        self.build()
        self.bind_keys()
        self.calc_diff()
        self.calc_add()
        root.protocol("WM_DELETE_WINDOW", self.close)

    def load(self):
        try:
            with open(self.path, encoding="utf-8") as f:
                d = json.load(f)
            return d if isinstance(d, dict) else {}
        except (OSError, ValueError):
            return {}

    def save(self):
        d = {"a": self.a.get(), "b": self.b.get(), "inclusive": self.inclusive.get(),
             "base": self.base.get(), "n": self.n.get()}
        try:
            with open(self.path, "w", encoding="utf-8") as f:
                json.dump(d, f)
        except OSError:
            pass

    def build(self):
        main = ttk.Frame(self.root, padding=12)
        main.pack(fill="both", expand=True)
        box = ttk.LabelFrame(main, text="Between two dates", padding=8)
        box.pack(fill="x")
        ttk.Label(box, text="From").grid(row=0, column=0, sticky="w")
        self.a_entry = ttk.Entry(box, textvariable=self.a, width=16)
        self.a_entry.grid(row=0, column=1, padx=6, pady=2)
        ttk.Label(box, text="To").grid(row=1, column=0, sticky="w")
        b_entry = ttk.Entry(box, textvariable=self.b, width=16)
        b_entry.grid(row=1, column=1, padx=6, pady=2)
        ttk.Button(box, text="Today", command=lambda: self.b.set(dt.date.today().isoformat())).grid(row=1, column=2)
        ttk.Button(box, text="Swap", command=self.swap).grid(row=0, column=2)
        ttk.Checkbutton(box, text="Count both end dates", variable=self.inclusive,
                        command=self.calc_diff).grid(row=2, column=0, columnspan=3, sticky="w")
        ttk.Button(box, text="Calculate", command=self.calc_diff).grid(row=3, column=0, pady=4, sticky="w")
        ttk.Label(box, textvariable=self.diff_out, justify="left", font=("TkFixedFont", 11)).grid(
            row=4, column=0, columnspan=3, sticky="w")
        box2 = ttk.LabelFrame(main, text="Add or subtract days", padding=8)
        box2.pack(fill="x", pady=12)
        ttk.Label(box2, text="Start").grid(row=0, column=0, sticky="w")
        self.base_entry = ttk.Entry(box2, textvariable=self.base, width=16)
        self.base_entry.grid(row=0, column=1, padx=6, pady=2)
        ttk.Label(box2, text="Days (+/-)").grid(row=1, column=0, sticky="w")
        n_entry = ttk.Entry(box2, textvariable=self.n, width=16)
        n_entry.grid(row=1, column=1, padx=6, pady=2)
        ttk.Button(box2, text="Calculate", command=self.calc_add).grid(row=2, column=0, pady=4, sticky="w")
        ttk.Label(box2, textvariable=self.add_out, justify="left", font=("TkFixedFont", 11)).grid(
            row=3, column=0, columnspan=3, sticky="w")
        ttk.Label(main, text="Accepted: 2026-12-17, 17/12/2026, 17.12.2026, 17 Dec 2026, today",
                  foreground="#555").pack(anchor="w")
        for e in (self.a_entry, b_entry):
            e.bind("<Return>", lambda ev: self.calc_diff())
        for e in (self.base_entry, n_entry):
            e.bind("<Return>", lambda ev: self.calc_add())

    def bind_keys(self):
        r = self.root
        r.bind("<Control-Return>", lambda e: (self.calc_diff(), self.calc_add()))
        r.bind("<Control-t>", lambda e: self.b.set(dt.date.today().isoformat()) or self.calc_diff())
        r.bind("<Control-s>", lambda e: self.swap())
        r.bind("<Control-q>", lambda e: self.close())

    def swap(self):
        x, y = self.a.get(), self.b.get()
        self.a.set(y)
        self.b.set(x)
        self.calc_diff()

    def calc_diff(self):
        a, b = parse_date(self.a.get()), parse_date(self.b.get())
        if a is None or b is None:
            self.diff_out.set("Could not read one of the dates.")
            return
        sign = ""
        if a > b:
            a, b = b, a
            sign = " (To is earlier than From)"
        extra = 1 if self.inclusive.get() else 0
        days = (b - a).days + extra
        wd = workdays_between(a, b + dt.timedelta(days=extra))
        y, m, d = months_days(a, b)
        self.diff_out.set(
            "Days:      %d%s\nWeeks:     %d weeks, %d days\nWorkdays:  %d (Mon-Fri)\n"
            "Calendar:  %d y, %d m, %d d" % (days, sign, days // 7, days % 7, wd, y, m, d))
        self.save()

    def calc_add(self):
        base = parse_date(self.base.get())
        try:
            n = int(self.n.get().strip().replace("+", ""))
        except ValueError:
            self.add_out.set("Days must be a whole number, like 30 or -14.")
            return
        if base is None:
            self.add_out.set("Could not read the start date.")
            return
        try:
            res = base + dt.timedelta(days=n)
        except OverflowError:
            self.add_out.set("That date is out of range.")
            return
        self.add_out.set("Result:    %s\nWeekday:   %s" % (res.isoformat(), res.strftime("%A")))
        self.save()

    def close(self):
        self.save()
        self.root.destroy()


def main(_autoclose_ms=None):
    root = tk.Tk()
    DaylyApp(root)
    if _autoclose_ms:
        root.after(_autoclose_ms, root.destroy)
    root.mainloop()


if __name__ == "__main__":
    main()
