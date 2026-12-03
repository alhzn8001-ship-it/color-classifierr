"""Color classifier project using K-nearest neighbors (KNN).
Run: python color_classifier.py
"""
import tkinter as tk
from tkinter import filedialog, messagebox
from PIL import Image, ImageTk
import math

# Small labeled RGB training set (representative examples for each color).
TRAINING_DATA = [
    ((255, 0, 0), "أحمر"), ((200, 25, 35), "أحمر"), ((150, 10, 20), "أحمر"),
    ((0, 255, 0), "أخضر"), ((30, 170, 55), "أخضر"), ((10, 100, 25), "أخضر"),
    ((0, 0, 255), "أزرق"), ((40, 80, 190), "أزرق"), ((15, 30, 120), "أزرق"),
    ((255, 255, 0), "أصفر"), ((220, 190, 30), "أصفر"), ((170, 150, 10), "أصفر"),
    ((255, 165, 0), "برتقالي"), ((220, 110, 10), "برتقالي"), ((180, 75, 15), "برتقالي"),
    ((128, 0, 128), "بنفسجي"), ((160, 60, 170), "بنفسجي"), ((85, 20, 100), "بنفسجي"),
    ((255, 255, 255), "أبيض"), ((220, 220, 220), "أبيض"), ((190, 190, 190), "أبيض"),
    ((0, 0, 0), "أسود"), ((35, 35, 35), "أسود"), ((70, 70, 70), "أسود"),
    ((128, 128, 128), "رمادي"), ((105, 110, 115), "رمادي"), ((150, 145, 140), "رمادي"),
    ((165, 95, 45), "بني"), ((120, 70, 35), "بني"), ((195, 130, 75), "بني"),
]


def classify_rgb(rgb, k=3):
    """Return the majority label among the k nearest labeled RGB examples."""
    distances = []
    for sample, label in TRAINING_DATA:
        distance = math.sqrt(sum((a - b) ** 2 for a, b in zip(rgb, sample)))
        distances.append((distance, label))
    nearest = sorted(distances, key=lambda item: item[0])[:k]
    votes = {}
    for distance, label in nearest:
        votes[label] = votes.get(label, 0) + 1
    # Resolve equal votes by the closest example.
    return max(votes, key=lambda label: (votes[label], -min(d for d, name in nearest if name == label)))


class ColorClassifierApp:
    def __init__(self, root):
        self.root = root
        self.root.title("نظام التعرّف على الألوان وتصنيفها")
        self.root.geometry("900x650")
        self.root.minsize(700, 520)
        self.root.configure(bg="#f3f6fb")
        self.image = None
        self.tk_image = None

        tk.Label(root, text="نظام التعرّف على الألوان وتصنيفها", font=("Arial", 22, "bold"),
                 bg="#f3f6fb", fg="#183153").pack(pady=(18, 4))
        tk.Label(root, text="حمّل صورة ثم انقر على أي نقطة لمعرفة لونها", font=("Arial", 12),
                 bg="#f3f6fb", fg="#53657d").pack(pady=(0, 12))
        tk.Button(root, text="اختيار صورة", command=self.open_image, font=("Arial", 12, "bold"),
                  bg="#2563eb", fg="white", activebackground="#1d4ed8", relief="flat",
                  padx=18, pady=8).pack(pady=5)

        self.canvas = tk.Canvas(root, bg="white", highlightthickness=1, highlightbackground="#ccd5e1")
        self.canvas.pack(fill="both", expand=True, padx=28, pady=14)
        self.canvas.bind("<Button-1>", self.pick_color)
        self.result = tk.Label(root, text="لم يتم اختيار لون بعد", font=("Arial", 15, "bold"),
                               bg="#f3f6fb", fg="#183153")
        self.result.pack(pady=(0, 18))
        root.bind("<Configure>", self.resize_image)

    def open_image(self):
        path = filedialog.askopenfilename(title="اختر صورة", filetypes=[("صور", "*.png *.jpg *.jpeg *.bmp *.gif")])
        if not path:
            return
        try:
            self.image = Image.open(path).convert("RGB")
            self.show_image()
        except Exception as exc:
            messagebox.showerror("خطأ", f"تعذر فتح الصورة:\n{exc}")

    def show_image(self):
        if self.image is None:
            return
        width = max(self.canvas.winfo_width(), 200)
        height = max(self.canvas.winfo_height(), 150)
        preview = self.image.copy()
        preview.thumbnail((width - 12, height - 12), Image.Resampling.LANCZOS)
        self.tk_image = ImageTk.PhotoImage(preview)
        self.canvas.delete("all")
        self.canvas.create_image(width // 2, height // 2, image=self.tk_image, anchor="center")
        self.display_box = (width // 2 - preview.width // 2, height // 2 - preview.height // 2,
                           preview.width, preview.height)

    def resize_image(self, _event=None):
        if self.image is not None:
            self.root.after_idle(self.show_image)

    def pick_color(self, event):
        if self.image is None:
            messagebox.showinfo("تنبيه", "اختر صورة أولاً")
            return
        x0, y0, shown_w, shown_h = self.display_box
        x, y = event.x - x0, event.y - y0
        if not (0 <= x < shown_w and 0 <= y < shown_h):
            return
        px = min(self.image.width - 1, int(x * self.image.width / shown_w))
        py = min(self.image.height - 1, int(y * self.image.height / shown_h))
        rgb = self.image.getpixel((px, py))
        label = classify_rgb(rgb)
        hex_value = "#{:02X}{:02X}{:02X}".format(*rgb)
        self.result.config(text=f"التصنيف: {label}    |    RGB: {rgb}    |    HEX: {hex_value}", fg="#183153")


if __name__ == "__main__":
    root = tk.Tk()
    app = ColorClassifierApp(root)
    root.mainloop()
