import customtkinter as ctk
from tkinter import messagebox
from datetime import datetime, timedelta
from database import get_unique_classes, search_images
from pathlib import Path

class SearchWindow(ctk.CTkToplevel):
    def __init__(self, parent):
        super().__init__(parent)
        self.title("Продвинутый поиск")
        self.geometry("800x700")
        self.parent = parent

        ctk.set_appearance_mode("dark")

        self.search_results = []
        self.selected_classes = set()

        self.create_widgets()

        self.load_classes()
    
    def create_widgets(self):
        main_scrollable = ctk.CTkScrollableFrame(
            self,
            fg_color="#1e1e1e",
            scrollbar_button_color="#363636",
            scrollbar_button_hover_color="#4a4a4a"
        )
        main_scrollable.pack(fill="both", expand=True, padx=20, pady=20)
  
        search_frame = ctk.CTkFrame(main_scrollable, fg_color="#2b2b2b")
        search_frame.pack(fill="x", padx=0, pady=(0, 10))

        ctk.CTkLabel(
            search_frame, 
            text="Параметры поиска", 
            font=("Arial", 14, "bold"),
            text_color="white"
        ).pack(anchor="w", padx=15, pady=(10, 5))

        separator = ctk.CTkFrame(search_frame, height=1, fg_color="#363636")
        separator.pack(fill="x", padx=15, pady=5)

        ctk.CTkLabel(
            search_frame, 
            text="Объекты для поиска:", 
            font=("Arial", 12),
            text_color="white"
        ).pack(anchor="w", padx=15, pady=(5, 0))
    
        self.classes_scrollable = ctk.CTkScrollableFrame(
            search_frame, 
            height=120,
            fg_color="#1e1e1e",
            scrollbar_button_color="#363636"
        )
        self.classes_scrollable.pack(fill="x", padx=10, pady=5)
  
        date_frame = ctk.CTkFrame(search_frame, fg_color="#2b2b2b")
        date_frame.pack(fill="x", padx=15, pady=10)
        
        ctk.CTkLabel(
            date_frame, 
            text="Период:",
            text_color="white"
        ).grid(row=0, column=0, padx=(0, 10), pady=5, sticky="w")

        today = datetime.now().strftime("%Y-%m-%d")
        week_ago = (datetime.now() - timedelta(days=7)).strftime("%Y-%m-%d")
        
        self.date_from = ctk.StringVar(value=week_ago)
        self.date_to = ctk.StringVar(value=today)
        
        ctk.CTkEntry(
            date_frame, 
            textvariable=self.date_from, 
            width=120,
            fg_color="#363636",
            text_color="white",
            border_color="#4a4a4a"
        ).grid(row=0, column=1, padx=5, pady=5)
        
        ctk.CTkLabel(
            date_frame, 
            text="до",
            text_color="gray"
        ).grid(row=0, column=2, padx=5, pady=5)
        
        ctk.CTkEntry(
            date_frame, 
            textvariable=self.date_to, 
            width=120,
            fg_color="#363636",
            text_color="white",
            border_color="#4a4a4a"
        ).grid(row=0, column=3, padx=5, pady=5)

        ctk.CTkButton(
            search_frame,
            text="Найти изображения",
            command=self.perform_search,
            fg_color="#1f538d",
            hover_color="#14375e",
            height=40,
            font=("Arial", 12, "bold")
        ).pack(pady=(5, 15), padx=15)

        result_frame = ctk.CTkFrame(main_scrollable, fg_color="#2b2b2b")
        result_frame.pack(fill="both", expand=True, padx=0, pady=0)

        ctk.CTkLabel(
            result_frame, 
            text="Результаты поиска", 
            font=("Arial", 14, "bold"),
            text_color="white"
        ).pack(anchor="w", padx=15, pady=(10, 5))

        separator2 = ctk.CTkFrame(result_frame, height=1, fg_color="#363636")
        separator2.pack(fill="x", padx=15, pady=5)

        self.result_count_label = ctk.CTkLabel(
            result_frame,
            text="Найдено: 0",
            font=("Arial", 11),
            text_color="green"
        )
        self.result_count_label.pack(anchor="w", padx=15, pady=(0, 10))
        
        self.results_scrollable = ctk.CTkScrollableFrame(
            result_frame,
            fg_color="#1e1e1e",
            scrollbar_button_color="#363636",
            scrollbar_button_hover_color="#4a4a4a"
        )
        self.results_scrollable.pack(fill="both", expand=True, padx=10, pady=(0, 10))

        self.results_container = ctk.CTkFrame(
            self.results_scrollable,
            fg_color="#1e1e1e"
        )
        self.results_container.pack(fill="both", expand=True, padx=0, pady=0)

        ctk.CTkButton(
            main_scrollable,
            text="Закрыть",
            command=self.destroy,
            width=100,
            height=35,
            fg_color="#363636",
            hover_color="#2b2b2b"
        ).pack(pady=(10, 0))
    
    def load_classes(self):
        for widget in self.classes_scrollable.winfo_children():
            widget.destroy()

        unique_classes = get_unique_classes()

        self.class_vars = {}
        for cls in unique_classes:
            var = ctk.BooleanVar()
            self.class_vars[cls] = var
            
            checkbox = ctk.CTkCheckBox(
                self.classes_scrollable,
                text=cls,
                variable=var,
                command=self.update_result_count,
                fg_color="#1f538d",
                hover_color="#14375e",
                text_color="white"
            )
            checkbox.pack(anchor="w", padx=5, pady=2)
    
    def create_result_widget(self, result_data, index):
        image_id, path, objects, date = result_data  # <-- Добавлено image_id

        bg_color = "#2b2b2b" if index % 2 == 0 else "#363636"
        hover_color = "#1f538d"  # Цвет при наведении

        result_frame = ctk.CTkFrame(
            self.results_container,
            fg_color=bg_color,
            height=35
        )
        result_frame.pack(fill="x", padx=0, pady=(0, 1))
        result_frame.pack_propagate(False)

        result_frame.path = path
        result_frame.objects = objects  
        result_frame.date = date
        result_frame.image_id = image_id

        display_path = path
        if len(path) > 60:
            display_path = f"...{path[-57:]}"
        
        path_label = ctk.CTkLabel(
            result_frame,
            text=display_path,
            anchor="w",
            fg_color="transparent",
            text_color="white",
            cursor="hand2"
        )
        path_label.pack(side="left", fill="both", expand=True, padx=10)

        objects_text = objects if objects else "Не обнаружены"
        display_objects = objects_text[:30] + ("..." if len(objects_text) > 30 else "")
        ctk.CTkLabel(
            result_frame,
            text=display_objects,
            width=150,
            anchor="w",
            fg_color="transparent",
            text_color="white"
        ).pack(side="left", fill="y", padx=5)

        ctk.CTkLabel(
            result_frame,
            text=date,
            width=100,
            anchor="center",
            fg_color="transparent",
            text_color="white"
        ).pack(side="left", fill="y", padx=5)

        def on_enter(e):
            for widget in result_frame.winfo_children():
                if isinstance(widget, ctk.CTkLabel):
                    widget.configure(fg_color=hover_color)
            result_frame.configure(fg_color=hover_color)
        
        def on_leave(e):
            for widget in result_frame.winfo_children():
                if isinstance(widget, ctk.CTkLabel):
                    widget.configure(fg_color="transparent")
            result_frame.configure(fg_color=bg_color)
        
        def on_click(e):
            self.open_image(path)

        for widget in result_frame.winfo_children():
            widget.bind("<Enter>", on_enter)
            widget.bind("<Leave>", on_leave)
            widget.bind("<Button-1>", on_click)
        
        result_frame.bind("<Enter>", on_enter)
        result_frame.bind("<Leave>", on_leave)
        result_frame.bind("<Button-1>", on_click)

        result_frame.bind("<Double-1>", lambda e: self.open_image(path))
        
        return result_frame
    
    def update_result_count(self):
        try:
            selected_classes = [cls for cls, var in self.class_vars.items() if var.get()]
            date_from = self.date_from.get()
            date_to = self.date_to.get()
            
            results = search_images(
                classes=selected_classes if selected_classes else None,
                date_from=date_from if date_from else None,
                date_to=date_to if date_to else None
            )
            self.result_count_label.configure(text=f"Найдено: {len(results)}")
        except Exception as e:
            self.result_count_label.configure(text=f"Найдено: 0")
    
    def perform_search(self):
        for widget in self.results_container.winfo_children():
            widget.destroy()
        
        selected_classes = [cls for cls, var in self.class_vars.items() if var.get()]
        date_from = self.date_from.get()
        date_to = self.date_to.get()
        
        if not selected_classes and not date_from and not date_to:
            messagebox.showinfo("Информация", "Задайте хотя бы один параметр поиска")
            return
        
        try:
            results = search_images(
                classes=selected_classes if selected_classes else None,
                date_from=date_from if date_from else None,
                date_to=date_to if date_to else None
            )
            
            self.search_results = results

            for i, result in enumerate(results):
                self.create_result_widget(result, i)
     
            self.result_count_label.configure(text=f"Найдено: {len(results)}")
 
            if self.parent and hasattr(self.parent, 'add_log'):
                self.parent.add_log(f"Найдено изображений: {len(results)}")
            
            if len(results) == 0:
                no_results_frame = ctk.CTkFrame(
                    self.results_container,
                    fg_color="#1e1e1e",
                    height=100
                )
                no_results_frame.pack(fill="both", expand=True, padx=0, pady=0)
                
                ctk.CTkLabel(
                    no_results_frame,
                    text="Результатов не найдено",
                    font=("Arial", 14),
                    text_color="gray"
                ).pack(expand=True)
                
                ctk.CTkLabel(
                    no_results_frame,
                    text="Попробуйте изменить параметры поиска",
                    font=("Arial", 12),
                    text_color="darkgray"
                ).pack(expand=True)
                
        except Exception as e:
            messagebox.showerror("Ошибка", f"Ошибка при поиске: {str(e)}")
            if self.parent and hasattr(self.parent, 'add_log'):
                self.parent.add_log(f"Ошибка поиска: {str(e)}")
    
    def open_image(self, path):
        try:
            if Path(path).exists():
                import os
                os.startfile(path)
                if self.parent and hasattr(self.parent, 'add_log'):
                    self.parent.add_log(f"Открыт файл: {Path(path).name}")
            else:
                messagebox.showwarning("Файл не найден", f"Файл не существует:\n{path}")
                
        except Exception as e:
            messagebox.showerror("Ошибка", f"Не удалось открыть файл:\n{str(e)}")
            
            if self.parent and hasattr(self.parent, 'add_log'):
                self.parent.add_log(f"Ошибка открытия файла: {str(e)}")