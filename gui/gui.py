import customtkinter as ctk
from tkinter import filedialog, messagebox
from pathlib import Path
from detector import detect_objects
from database import save_image_record, search_images_by_object, init_db

class App(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("Ice")
        self.geometry("600x500")

        init_db()

        self.folder_btn = ctk.CTkButton(self, text="Выбрать папку", command=self.process_folder)
        self.file_btn = ctk.CTkButton(self, text="Выбрать файл", command=self.process_file)
        self.search_entry = ctk.CTkEntry(self, placeholder_text="Например: car, person...")
        self.search_btn = ctk.CTkButton(self, text="Найти изображения", command=self.search)
        self.result_box = ctk.CTkTextbox(self, height=200)

        self.folder_btn.pack(pady=10)
        self.file_btn.pack(pady=10)
        self.search_entry.pack(pady=10, fill="x", padx=20)
        self.search_btn.pack(pady=5)
        self.result_box.pack(pady=10, fill="both", expand=True, padx=20)

    def process_file(self):
        path = filedialog.askopenfilename(filetypes=[("Images", "*.jpg *.png *.jpeg")])
        if path:
            self.classify_and_save(path)

    def process_folder(self):
        folder = filedialog.askdirectory()
        if folder:
            for img in Path(folder).glob("*.jpg"):
                self.classify_and_save(str(img))
            for img in Path(folder).glob("*.png"):
                self.classify_and_save(str(img))
            messagebox.showinfo("Готово", "Папка обработана!")

    def classify_and_save(self, path):
        objects = detect_objects(path)
        save_image_record(path, objects)
        self.result_box.insert("end", f"{path} → {objects}\n")

    def search(self):
        query = self.search_entry.get().strip()
        if not query:
            return
        results = search_images_by_object(query)
        self.result_box.delete("0.0", "end")
        if results:
            for r in results:
                self.result_box.insert("end", f"Найдено: {r}\n")
        else:
            self.result_box.insert("end", "Ничего не найдено.\n")