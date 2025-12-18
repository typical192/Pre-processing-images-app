import tkinter as tk
from tkinter import filedialog, messagebox
from PIL import Image
from filters import (
    apply_grayscale,
    apply_sepia,
    apply_invert,
    apply_blur,
    apply_brightness
)
from utils import pil_to_tk


class ImageEditorApp:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("Мини-редактор изображений")
        self.root.geometry("1150x780")

        self.original_image = None
        self.current_image = None
        self.tk_image = None
        self.history = []

        self.processing_mode = tk.StringVar(value="full")

        self.roi = None
        self.start_x = self.start_y = 0

        self.scale_x = 1.0
        self.scale_y = 1.0

        self._build_ui()


    def _build_ui(self):
        left = tk.Frame(self.root, width=240, padx=8, pady=8)
        left.pack(side="left", fill="y")

        tk.Button(left, text="Открыть изображение", width=24,
                  command=self.open_image).pack(pady=4)

        tk.Button(left, text="Сохранить результат", width=24,
                  command=self.save_image).pack(pady=4)

        tk.Label(left, text="Режим обработки").pack(anchor="w", pady=6)

        tk.Radiobutton(left, text="Полное изображение",
                       variable=self.processing_mode,
                       value="full").pack(anchor="w")

        tk.Radiobutton(left, text="Частичная (ROI)",
                       variable=self.processing_mode,
                       value="roi").pack(anchor="w")

        tk.Label(left, text="Фильтры").pack(anchor="w", pady=8)

        tk.Button(left, text="Чёрно-белый", width=24,
                  command=lambda: self.apply_filter(apply_grayscale, GRAYSCALE_INFO)).pack(pady=2)

        tk.Button(left, text="Сепия", width=24,
                  command=lambda: self.apply_filter(apply_sepia, SEPIA_INFO)).pack(pady=2)

        tk.Button(left, text="Инверсия", width=24,
                  command=lambda: self.apply_filter(apply_invert, INVERT_INFO)).pack(pady=2)

        tk.Button(left, text="Размытие", width=24,
                  command=lambda: self.apply_filter(apply_blur, BLUR_INFO)).pack(pady=2)

        tk.Label(left, text="Яркость").pack(anchor="w", pady=8)

        self.brightness = tk.Scale(
            left, from_=0.2, to=2.0, resolution=0.1,
            orient="horizontal", length=200,
            command=self.preview_brightness
        )
        self.brightness.set(1.0)
        self.brightness.pack()

        tk.Button(left, text="Применить яркость", width=24,
                  command=self.apply_brightness).pack(pady=4)

        tk.Label(left, text="История").pack(anchor="w", pady=8)

        tk.Button(left, text="Отменить", width=24,
                  command=self.undo).pack(pady=2)

        tk.Button(left, text="Сбросить к оригиналу", width=24,
                  command=self.reset_to_original).pack(pady=2)


        right = tk.Frame(self.root)
        right.pack(side="right", fill="both", expand=True)

        self.canvas = tk.Canvas(right, bg="#dcdcdc", height=460)
        self.canvas.pack(fill="both", expand=True)

        self.canvas.bind("<ButtonPress-1>", self.start_roi)
        self.canvas.bind("<B1-Motion>", self.draw_roi)
        self.canvas.bind("<ButtonRelease-1>", self.end_roi)

        self.info_text = tk.Text(
            right, height=16, wrap="word",
            bg="#f6f6f6", padx=10, pady=10
        )
        self.info_text.pack(fill="x")

        self.info_text.tag_configure(
            "title",
            font=("Segoe UI", 14, "bold"),
            spacing3=10
        )
        self.info_text.tag_configure(
            "subtitle",
            font=("Segoe UI", 11, "bold"),
            spacing1=8,
            spacing3=4
        )
        self.info_text.tag_configure(
            "body",
            font=("Segoe UI", 11),
            spacing3=6
        )

        self.update_info("Загрузите изображение и выберите фильтр.")


    def apply_filter(self, func, info):
        if not self.current_image:
            return

        self.history.append(self.current_image.copy())

        if self.processing_mode.get() == "full" or not self.roi:
            self.current_image = func(self.current_image)
        else:
            x1, y1, x2, y2 = self.roi
            region = self.current_image.crop((x1, y1, x2, y2))
            region = func(region)
            self.current_image.paste(region, (x1, y1))

        self.update_canvas()
        self.update_info(info)

    def preview_brightness(self, val):
        if not self.current_image:
            return

        factor = float(val)

        if self.processing_mode.get() == "full" or not self.roi:
            img = apply_brightness(self.current_image, factor)
        else:
            img = self.current_image.copy()
            x1, y1, x2, y2 = self.roi
            region = img.crop((x1, y1, x2, y2))
            region = apply_brightness(region, factor)
            img.paste(region, (x1, y1))

        self.display_image(img)
        self.update_info(BRIGHTNESS_INFO)

    def apply_brightness(self):
        if not self.current_image:
            return

        self.history.append(self.current_image.copy())
        factor = self.brightness.get()

        if self.processing_mode.get() == "full" or not self.roi:
            self.current_image = apply_brightness(self.current_image, factor)
        else:
            x1, y1, x2, y2 = self.roi
            region = self.current_image.crop((x1, y1, x2, y2))
            region = apply_brightness(region, factor)
            self.current_image.paste(region, (x1, y1))

        self.update_canvas()
        self.update_info(BRIGHTNESS_INFO)


    def start_roi(self, event):
        if self.processing_mode.get() != "roi":
            return
        self.start_x = event.x
        self.start_y = event.y
        self.canvas.delete("roi")

    def draw_roi(self, event):
        if self.processing_mode.get() != "roi":
            return
        self.canvas.delete("roi")
        self.canvas.create_rectangle(
            self.start_x, self.start_y,
            event.x, event.y,
            outline="red", width=2, tag="roi"
        )

    def end_roi(self, event):
        if self.processing_mode.get() != "roi":
            return

        x1 = min(self.start_x, event.x)
        y1 = min(self.start_y, event.y)
        x2 = max(self.start_x, event.x)
        y2 = max(self.start_y, event.y)

        self.roi = (
            int(x1 * self.scale_x),
            int(y1 * self.scale_y),
            int(x2 * self.scale_x),
            int(y2 * self.scale_y)
        )



    def update_info(self, text):
        self.info_text.config(state="normal")
        self.info_text.delete("1.0", "end")

        for line in text.split("\n"):
            if not line.strip():
                self.info_text.insert("end", "\n")
            elif line.endswith(":"):
                self.info_text.insert("end", line + "\n", "subtitle")
            elif "Фильтр" in line or "Регулировка" in line:
                self.info_text.insert("end", line + "\n", "title")
            else:
                self.info_text.insert("end", line + "\n", "body")

        self.info_text.config(state="disabled")

    def open_image(self):
        path = filedialog.askopenfilename()
        if not path:
            return
        img = Image.open(path).convert("RGB")
        self.original_image = img.copy()
        self.current_image = img
        self.update_canvas()

    def save_image(self):
        if not self.current_image:
            return
        path = filedialog.asksaveasfilename(defaultextension=".png")
        if path:
            self.current_image.save(path)

    def display_image(self, img):
        self._draw_image(img)

    def update_canvas(self):
        if self.current_image:
            self._draw_image(self.current_image)

    def _draw_image(self, img):
        canvas_w = self.canvas.winfo_width()
        canvas_h = self.canvas.winfo_height()

        img_w, img_h = img.size
        scale = min(canvas_w / img_w, canvas_h / img_h)

        new_w = int(img_w * scale)
        new_h = int(img_h * scale)

        self.scale_x = img_w / new_w
        self.scale_y = img_h / new_h

        img = img.resize((new_w, new_h))
        self.tk_image = pil_to_tk(img)

        self.canvas.delete("all")
        self.canvas.create_image(0, 0, image=self.tk_image, anchor="nw")

    def undo(self):
        if not self.history:
            messagebox.showinfo("Отмена", "Нет действий для отмены")
            return
        self.current_image = self.history.pop()
        self.update_canvas()
        self.update_info("Выполнен откат к предыдущему состоянию изображения.")

    def reset_to_original(self):
        if not self.original_image:
            return
        self.history.append(self.current_image.copy())
        self.current_image = self.original_image.copy()
        self.roi = None
        self.update_canvas()
        self.update_info(
            "Изображение сброшено к оригинальному состоянию.\n"
            "Все применённые фильтры отменены."
        )

    def run(self):
        self.root.mainloop()




GRAYSCALE_INFO = """Фильтр «Чёрно-белый»

Назначение:
Фильтр предназначен для преобразования цветного изображения в оттенки серого.
Используется при анализе изображений, распознавании объектов, сегментации,
а также как предварительный этап для других алгоритмов обработки.

Теоретические основы:
Человеческий глаз по-разному воспринимает цвета. Наибольшую чувствительность
глаз имеет к зелёному цвету, наименьшую — к синему. Поэтому используется
взвешенная формула яркости.

Математическая модель:
Gray = 0.299·R + 0.587·G + 0.114·B

Алгоритм:
1. Получить значения R, G, B пикселя
2. Вычислить яркость по формуле
3. Записать результат во все каналы RGB

Реализация:
Функция apply_grayscale() в модуле filters.py
"""

SEPIA_INFO = """Фильтр «Сепия»

Назначение:
Создание эффекта старой фотографии с преобладанием коричневых оттенков.
Часто используется в художественной обработке изображений.

Теория:
Эффект сепии достигается линейным преобразованием цветовых каналов,
при котором усиливаются красный и зелёный компоненты.

Математическая модель:
R' = 0.393R + 0.769G + 0.189B
G' = 0.349R + 0.686G + 0.168B
B' = 0.272R + 0.534G + 0.131B

Алгоритм:
1. Считать RGB значения пикселя
2. Вычислить новые значения каналов
3. Ограничить значения диапазоном [0;255]

Реализация:
Функция apply_sepia() в модуле filters.py
"""

INVERT_INFO = """Фильтр «Инверсия»

Назначение:
Получение негативного изображения.
Используется для визуального анализа, выделения деталей и спецэффектов.

Теория:
Инверсия основана на обращении интенсивности цвета.

Математическая формула:
C' = 255 - C

Алгоритм:
1. Для каждого канала пикселя
2. Вычесть значение из 255
3. Сформировать новый цвет

Реализация:
Функция apply_invert() в модуле filters.py
"""

BLUR_INFO = """Фильтр «Размытие»

Назначение:
Сглаживание изображения, уменьшение шумов и мелких деталей.

Теория:
Используется гауссов фильтр, основанный на нормальном распределении.
Каждый пиксель заменяется взвешенным средним соседних пикселей.

Математическая модель:
G(x,y) = exp(-(x² + y²) / (2σ²))

Алгоритм:
1. Формирование гауссова ядра
2. Нормализация коэффициентов
3. Свёртка изображения с ядром

Реализация:
Функция apply_blur() в модуле filters.py
"""	

BRIGHTNESS_INFO = """Регулировка яркости

Назначение:
Изменение общей яркости изображения для улучшения визуального восприятия.

Теория:
Яркость регулируется путём масштабирования значений каналов RGB.

Математическая модель:
C' = C · k, где k — коэффициент яркости

Алгоритм:
1. Получить коэффициент яркости
2. Умножить каждый канал на коэффициент
3. Ограничить значения до 255

Реализация:
Функция apply_brightness() в модуле filters.py
"""