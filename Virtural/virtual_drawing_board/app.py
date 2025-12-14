import tkinter as tk
from tkinter import colorchooser, filedialog, ttk
from PIL import ImageGrab

class DrawingBoard:
    def __init__(self, root):
        self.root = root
        root.title("Virtual Drawing Board")
        self.color = "#000000"
        self.brush_size = 5
        self.eraser_on = False
        self.strokes = []
        self.current_stroke = None

        # Layout
        self.controls = tk.Frame(root, padx=5, pady=5)
        self.controls.pack(side=tk.LEFT, fill=tk.Y)

        self.canvas = tk.Canvas(root, bg="white", width=800, height=600)
        self.canvas.pack(fill=tk.BOTH, expand=True)

        # Controls
        color_btn = tk.Button(self.controls, text="Color", command=self.choose_color)
        color_btn.pack(pady=4, fill=tk.X)

        eraser_btn = tk.Button(self.controls, text="Eraser", command=self.toggle_eraser)
        eraser_btn.pack(pady=4, fill=tk.X)

        undo_btn = tk.Button(self.controls, text="Undo", command=self.undo)
        undo_btn.pack(pady=4, fill=tk.X)

        clear_btn = tk.Button(self.controls, text="Clear", command=self.clear)
        clear_btn.pack(pady=4, fill=tk.X)

        save_btn = tk.Button(self.controls, text="Save", command=self.save)
        save_btn.pack(pady=4, fill=tk.X)

        tk.Label(self.controls, text="Brush size").pack(pady=(10,0))
        self.size_slider = ttk.Scale(self.controls, from_=1, to=50, orient=tk.HORIZONTAL, command=self.change_size)
        self.size_slider.set(self.brush_size)
        self.size_slider.pack(pady=4, fill=tk.X)

        # Bindings
        self.canvas.bind("<ButtonPress-1>", self.on_button_press)
        self.canvas.bind("<B1-Motion>", self.on_paint)
        self.canvas.bind("<ButtonRelease-1>", self.on_button_release)

    def choose_color(self):
        color = colorchooser.askcolor(color=self.color)[1]
        if color:
            self.color = color
            self.eraser_on = False

    def toggle_eraser(self):
        self.eraser_on = not self.eraser_on

    def change_size(self, val):
        try:
            self.brush_size = int(float(val))
        except Exception:
            pass

    def on_button_press(self, event):
        x, y = event.x, event.y
        fill = "white" if self.eraser_on else self.color
        self.current_stroke = self.canvas.create_line(x, y, x+1, y+1,
                                                      fill=fill,
                                                      width=self.brush_size,
                                                      capstyle=tk.ROUND,
                                                      joinstyle=tk.ROUND,
                                                      smooth=True)
        self.strokes.append(self.current_stroke)

    def on_paint(self, event):
        if self.current_stroke is None:
            return
        coords = list(self.canvas.coords(self.current_stroke))
        coords.extend([event.x, event.y])
        self.canvas.coords(self.current_stroke, *coords)

    def on_button_release(self, event):
        self.current_stroke = None

    def undo(self):
        if not self.strokes:
            return
        last = self.strokes.pop()
        self.canvas.delete(last)

    def clear(self):
        self.canvas.delete("all")
        self.strokes.clear()

    def save(self):
        # Save canvas area to an image using ImageGrab (works on Windows)
        file_path = filedialog.asksaveasfilename(defaultextension=".png",
                                                 filetypes=[("PNG files", "*.png"), ("All files", "*")])
        if not file_path:
            return
        # Calculate widget area on screen
        x = self.root.winfo_rootx() + self.canvas.winfo_x()
        y = self.root.winfo_rooty() + self.canvas.winfo_y()
        x1 = x + self.canvas.winfo_width()
        y1 = y + self.canvas.winfo_height()
        try:
            img = ImageGrab.grab(bbox=(x, y, x1, y1))
            img.save(file_path)
        except Exception as e:
            tk.messagebox.showerror("Save Error", f"Could not save image:\n{e}")


if __name__ == "__main__":
    root = tk.Tk()
    app = DrawingBoard(root)
    root.mainloop()
