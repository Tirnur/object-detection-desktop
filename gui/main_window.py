import customtkinter as ctk
from tkinter import filedialog, messagebox
from PIL import Image, ImageTk
from datetime import datetime
from pathlib import Path
from .db_editor_window import DBEditorWindow
from .search_window import SearchWindow
from .settings_window import SettingsWindow
from detector import Detector
from database import init_db, save_image, get_all_images, get_image_data, delete_record
import threading

class MainWindow(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("Ice")

        self.geometry("1100x850")

        ctk.set_appearance_mode("dark")
        ctk.set_default_color_theme("dark-blue")

        self.detector = Detector()
        init_db()

        self.curr_image = None
        self.curr_path = None
        self.selected = None

        self.create_widgets()
        self.load_settings()

        self.update()
        self.state('zoomed')
    
    def create_widgets(self):
        self.settings_frame = ctk.CTkFrame(self, height=60)
        self.settings_frame.pack(fill="x", padx=20, pady=(10, 5))
        self.settings_frame.pack_propagate(False)
        
        ctk.CTkLabel(self.settings_frame, text="Модель:").pack(side="left", padx=5)
        self.model_var = ctk.StringVar(value="yolov8m.pt")
        self.model_menu = ctk.CTkOptionMenu(
            self.settings_frame,
            values=["yolov8n.pt", "yolov8m.pt", "yolov8l.pt"],
            variable=self.model_var,
            command=self.change_model
        )
        self.model_menu.pack(side="left", padx=5)
        
        ctk.CTkButton(
            self.settings_frame, 
            text="настройки", 
            command=self.open_settings
        ).pack(side="right", padx=5)
   
        self.controls_frame = ctk.CTkFrame(self, height=50)
        self.controls_frame.pack(fill="x", padx=20, pady=5)
        self.controls_frame.pack_propagate(False)
        
        ctk.CTkButton(
            self.controls_frame, 
            text="Обработать папку", 
            command=self.process_folder,
            width=150
        ).pack(side="left", padx=10, pady=5)
        
        ctk.CTkButton(
            self.controls_frame, 
            text="Обработать файл", 
            command=self.process_file,
            width=150
        ).pack(side="left", padx=10, pady=5)
        
        ctk.CTkButton(
            self.controls_frame, 
            text="Поиск изображений", 
            command=self.open_search,
            width=150
        ).pack(side="right", padx=10, pady=5)
        
        ctk.CTkButton(
            self.controls_frame, 
            text="Редактировать БД", 
            command=self.open_db_editor,
            width=150
        ).pack(side="right", padx=10, pady=5)

        self.image_frame = ctk.CTkFrame(self, height=500, corner_radius=10)
        self.image_frame.pack(fill="x", padx=20, pady=10)
        self.image_frame.pack_propagate(False)
        
        self.image_label = ctk.CTkLabel(
            self.image_frame, 
            text="Обработанное изображение появится здесь",
            font=("Arial", 16),
            text_color="gray"
        )
        self.image_label.pack(expand=True, padx=20, pady=20)

        self.tabs_frame = ctk.CTkFrame(self, height=40)
        self.tabs_frame.pack(fill="x", padx=20, pady=(0, 5))
        self.tabs_frame.pack_propagate(False)
        
        self.log_button = ctk.CTkButton(
            self.tabs_frame,
            text="Логи",
            command=self.show_logs_tab,
            fg_color="green",
            hover_color="dark green"
        )
        self.log_button.pack(side="left", padx=5)
        
        self.db_button = ctk.CTkButton(
            self.tabs_frame,
            text="База данных",
            command=self.show_db_tab,
            fg_color="gray",
            hover_color="dark gray"
        )
        self.db_button.pack(side="left", padx=5)
  
        self.tab_content_frame = ctk.CTkFrame(self, height=200)
        self.tab_content_frame.pack(fill="x", padx=20, pady=(0, 10), expand=False)
        self.tab_content_frame.pack_propagate(False)
       
        self.create_logs_tab()
        self.create_db_tab()
        self.current_tab = "logs"
        self.show_logs_tab()
    
    def create_logs_tab(self):
        self.logs_frame = ctk.CTkFrame(self.tab_content_frame)
        
        self.log_text = ctk.CTkTextbox(
            self.logs_frame, 
            wrap="word",
            fg_color="#2b2b2b",
            text_color="white"
        )
        self.log_text.pack(fill="both", expand=True, padx=5, pady=5)
        self.log_text.configure(state="disabled")
    
    def create_db_tab(self):
        self.db_frame = ctk.CTkFrame(self.tab_content_frame)

        self.db_scrollable = ctk.CTkScrollableFrame(
            self.db_frame,
            fg_color="#2b2b2b"
        )
        self.db_scrollable.pack(fill="both", expand=True, padx=0, pady=0)

        header = ctk.CTkFrame(self.db_scrollable, fg_color="#363636", height=35)
        header.pack(fill="x", padx=0, pady=0)
        header.pack_propagate(False)
        
        ctk.CTkLabel(header, text="ID", width=60, anchor="center").pack(side="left", padx=(5, 0))
        ctk.CTkLabel(header, text="Путь к файлу", anchor="w").pack(side="left", fill="x", expand=True, padx=5)
        ctk.CTkLabel(header, text="Объекты", width=250, anchor="w").pack(side="left", padx=5)
        ctk.CTkLabel(header, text="Дата", width=150, anchor="center").pack(side="left", padx=(5, 5))
        
        # Контейнер для записей
        self.db_records_container = ctk.CTkFrame(self.db_scrollable, fg_color="#2b2b2b")
        self.db_records_container.pack(fill="x", padx=0, pady=0)
    
    def create_db_record(self, record, index):
        record_id, filepath, objects, date = record
        bg_color = "#2b2b2b" if index % 2 == 0 else "#363636"
        
        record_frame = ctk.CTkFrame(self.db_records_container, fg_color=bg_color, height=35)
        record_frame.pack(fill="x", padx=0, pady=1)
        record_frame.pack_propagate(False)
        
        # Сохраняем данные в атрибутах
        record_frame.record_id = record_id
        record_frame.filepath = filepath
        
        # ID
        ctk.CTkLabel(record_frame, text=str(record_id), width=60, anchor="center").pack(side="left", padx=(5, 0))
        # Путь
        filename = Path(filepath).name
        path_label = ctk.CTkLabel(record_frame, text=filename, anchor="w")
        path_label.pack(side="left", fill="x", expand=True, padx=5)
        # Объекты
        obj_text = objects[:40] + ("..." if len(objects) > 40 else "")
        ctk.CTkLabel(record_frame, text=obj_text, width=250, anchor="w").pack(side="left", padx=5)
        # Дата
        ctk.CTkLabel(record_frame, text=date, width=150, anchor="center").pack(side="left", padx=(5, 5))

        def on_click(e):
            self.select_db_record(record_frame)
        
        def on_double_click(e):
            self.on_db_double_click(record_frame.record_id, record_frame.filepath)
        
        def on_right_click(e):
            self.on_db_right_click(e, record_frame.record_id, Path(record_frame.filepath).name)
        
        record_frame.bind("<Button-1>", on_click)
        record_frame.bind("<Double-1>", on_double_click)
        record_frame.bind("<Button-3>", on_right_click)

        for child in record_frame.winfo_children():
            child.bind("<Button-1>", on_click)
            child.bind("<Double-1>", on_double_click)
            child.bind("<Button-3>", on_right_click)
    
    def select_db_record(self, record_frame):
        if self.selected:
            self.clear_selection()

        record_frame.configure(fg_color="#1f538d")
        for child in record_frame.winfo_children():
            if isinstance(child, ctk.CTkLabel):
                child.configure(text_color="white")
        
        self.selected = record_frame
    
    def clear_selection(self):
        if self.selected:
            index = self.get_record_index(self.selected.record_id)
            bg_color = "#2b2b2b" if index % 2 == 0 else "#363636"
            self.selected.configure(fg_color=bg_color)
            for child in self.selected.winfo_children():
                if isinstance(child, ctk.CTkLabel):
                    child.configure(text_color="white")
            self.selected = None
    
    def get_record_index(self, record_id):
        records = get_all_images()
        for i, record in enumerate(records):
            if record[0] == record_id:
                return i
        return 0
    
    def load_db_data(self):
        for widget in self.db_records_container.winfo_children():
            widget.destroy()
        
        records = get_all_images()
        for i, record in enumerate(records):
            self.create_db_record(record, i)
    
    def show_logs_tab(self):
        if self.current_tab == "logs":
            return
        
        if hasattr(self, 'current_tab_frame'):
            self.current_tab_frame.pack_forget()
        
        self.logs_frame.pack(fill="both", expand=True, padx=5, pady=5)
        self.current_tab_frame = self.logs_frame
        
        self.log_button.configure(fg_color="green", hover_color="dark green")
        self.db_button.configure(fg_color="gray", hover_color="dark gray")
        self.current_tab = "logs"
    
    def show_db_tab(self):
        if self.current_tab == "db":
            return
        
        if hasattr(self, 'current_tab_frame'):
            self.current_tab_frame.pack_forget()
        
        self.db_frame.pack(fill="both", expand=True, padx=5, pady=5)
        self.load_db_data()
        self.current_tab_frame = self.db_frame
        
        self.db_button.configure(fg_color="green", hover_color="dark green")
        self.log_button.configure(fg_color="gray", hover_color="dark gray")
        self.current_tab = "db"
 
    def load_settings(self):
        try:
            with open("settings.txt", "r") as f:
                model = f.read().strip()
                if model in ["yolov8n.pt", "yolov8m.pt", "yolov8l.pt"]:
                    self.model_var.set(model)
                    self.detector.set_model(model)
        except FileNotFoundError:
            pass
    
    def save_settings(self):
        with open("settings.txt", "w") as f:
            f.write(self.model_var.get())
    
    def change_model(self, model_name):
        self.add_log(f"Загрузка модели {model_name}...")
        self.detector.set_model(model_name)
        self.add_log(f"Модель {model_name} успешно загружена!")
        self.save_settings()
    
    def open_settings(self):
        SettingsWindow(self)
    
    def open_search(self):
        SearchWindow(self)
    
    def open_db_editor(self):
        DBEditorWindow(self)
    
    def process_file(self):
        path = filedialog.askopenfilename(filetypes=[("Images", "*.jpg *.jpeg *.png *.bmp *.tiff")])
        if path:
            self.classify_and_display(path)
    
    def process_folder(self):
        folder = filedialog.askdirectory()
        if not folder:
            return
        
        image_extensions = {'.jpg', '.jpeg', '.png', '.bmp', '.tiff'}
        image_files = [f for f in Path(folder).iterdir() if f.is_file() and f.suffix.lower() in image_extensions]
        
        if not image_files:
            messagebox.showinfo("Информация", "В папке не найдено изображений!")
            return
        
        self.add_log(f"Найдено {len(image_files)} изображений для обработки")
        
        def process_folder_thread():
            for image_path in image_files:
                self.classify_and_save_only(str(image_path))
            self.add_log(f"Обработка папки завершена!")
            messagebox.showinfo("Готово", f"Обработано {len(image_files)} изображений!")
            if self.current_tab == "db":
                self.load_db_data()
        
        threading.Thread(target=process_folder_thread, daemon=True).start()
    
    def classify_and_display(self, image_path):
        try:
            self.add_log(f"Обработка: {Path(image_path).name}")
            objects, bounding_boxes = self.detector.detect_objects(image_path)
            save_image(image_path, objects, bounding_boxes)
            self.add_log(f"   Найдены объекты: {', '.join(objects)}")
            
            annotated_image = self.detector.draw_bounding_boxes(image_path, bounding_boxes)
            if annotated_image:
                self.display_image(annotated_image, image_path)
            
            if self.current_tab == "db":
                self.load_db_data()
                
        except Exception as e:
            self.add_log(f"Ошибка при обработке {image_path}: {str(e)}")
            messagebox.showerror("Ошибка", f"Не удалось обработать файл:\n{str(e)}")
    
    def classify_and_save_only(self, image_path):
        try:
            objects, bounding_boxes = self.detector.detect_objects(image_path)
            save_image(image_path, objects, bounding_boxes)
            self.add_log(f"   {Path(image_path).name}: {', '.join(objects)}")
        except Exception as e:
            self.add_log(f"Ошибка {Path(image_path).name}: {str(e)}")
    
    def display_image(self, pil_image, image_path):
        max_width = 800
        max_height = 450
        
        original_width, original_height = pil_image.size
        ratio = min(max_width/original_width, max_height/original_height)
        new_width = int(original_width * ratio)
        new_height = int(original_height * ratio)
        
        resized_image = pil_image.resize((new_width, new_height), Image.Resampling.LANCZOS)
        photo = ImageTk.PhotoImage(resized_image)
        
        self.image_label.configure(image=photo, text="")
        self.image_label.image = photo
        self.curr_image = pil_image
        self.curr_path = image_path
    
    def on_db_double_click(self, image_id, image_path):
        image_data = get_image_data(image_id)
        
        if not image_data:
            messagebox.showwarning("Ошибка", f"Данные для изображения не найдены в БД")
            return
        
        if not Path(image_path).exists():
            messagebox.showwarning("Файл не найден", f"Файл не существует:\n{image_path}")
            return
        
        try:
            import json
            bounding_boxes = json.loads(image_data[1])
            
            annotated_image = self.detector.draw_bounding_boxes(image_path, bounding_boxes)
            
            if annotated_image:
                self.display_image(annotated_image, image_path)
                self.add_log(f"Показано изображение с bounding boxes: {Path(image_path).name}")
            else:
                pil_image = Image.open(image_path)
                self.display_image(pil_image, image_path)
                self.add_log(f"Показано оригинальное изображение: {Path(image_path).name}")
                
        except (json.JSONDecodeError, Exception) as e:
            pil_image = Image.open(image_path)
            self.display_image(pil_image, image_path)
            self.add_log(f"Показано оригинальное изображение: {Path(image_path).name}")
    
    def on_db_right_click(self, event, image_id, filename):
        if messagebox.askyesno("Подтверждение", f"Удалить запись для файла:\n{filename}?"):
            delete_record(image_id)
            self.load_db_data()
            self.add_log(f"  Удалена запись: {filename}")
            self.clear_selection()
    
    def add_log(self, message):
        self.log_text.configure(state="normal")
        self.log_text.insert("end", f"{datetime.now().strftime('%H:%M:%S')} - {message}\n")
        self.log_text.see("end")
        self.log_text.configure(state="disabled")
