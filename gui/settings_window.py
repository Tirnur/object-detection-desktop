import customtkinter as ctk
from tkinter import filedialog

class SettingsWindow(ctk.CTkToplevel):
    def __init__(self, parent):
        super().__init__(parent)
        self.title("настройки")
        self.geometry("500x400")
        self.parent = parent

        ctk.CTkLabel(self, text="Параметры детекции", font=("Arial", 14, "bold")).pack(pady=10)
        
        frame = ctk.CTkFrame(self)
        frame.pack(fill="x", padx=20, pady=5)
        
        ctk.CTkLabel(frame, text="Confidence threshold:").grid(row=0, column=0, padx=5, pady=5, sticky="w")
        self.conf_var = ctk.DoubleVar(value=0.25)
        ctk.CTkSlider(
            frame, 
            from_=0.1, 
            to=0.9, 
            variable=self.conf_var,
            command=lambda v: self.conf_label.configure(text=f"{float(v):.2f}")
        ).grid(row=0, column=1, padx=5, pady=5, sticky="ew")
        self.conf_label = ctk.CTkLabel(frame, text="0.25")
        self.conf_label.grid(row=0, column=2, padx=5, pady=5)

        ctk.CTkLabel(self, text="Своя модель YOLO", font=("Arial", 14, "bold")).pack(pady=10)
        
        custom_frame = ctk.CTkFrame(self)
        custom_frame.pack(fill="x", padx=20, pady=5)
        
        self.custom_model_path = ctk.StringVar()
        ctk.CTkEntry(custom_frame, textvariable=self.custom_model_path).pack(side="left", fill="x", expand=True, padx=5, pady=5)
        ctk.CTkButton(
            custom_frame, 
            text="Выбрать файл",
            command=self.select_custom_model
        ).pack(side="right", padx=5, pady=5)
        
        ctk.CTkButton(
            self, 
            text="Применить настройки", 
            command=self.apply_settings,
            fg_color="green"
        ).pack(pady=20)
    
    def select_custom_model(self):
        path = filedialog.askopenfilename(
            filetypes=[("YOLO Models", "*.pt")]
        )
        if path:
            self.custom_model_path.set(path)
    
    def apply_settings(self):
        conf_value = self.conf_var.get()

        custom_path = self.custom_model_path.get()
        if custom_path:
            self.parent.model_var.set(custom_path)
            self.parent.change_model(custom_path)
            self.parent.add_log(f"Загружена пользовательская модель: {Path(custom_path).name}")
        
        self.destroy()