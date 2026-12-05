import sys
import tkinter as tk
from pathlib import Path
from coach.app import Window

if __name__ == "__main__":
    root = tk.Tk()
    icon = Path(__file__).with_name("rota.ico")
    if icon.exists():
        root.iconbitmap(str(icon))
    app = Window(root)
    if "--smoke-test" in sys.argv:
        app.demo()
        root.after(350, app.close)
    root.mainloop()
