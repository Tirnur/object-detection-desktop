import customtkinter as ctk
from tkinter import messagebox
from database import get_all_images, delete_record
from pathlib import Path

class DBEditorWindow(ctk.CTkToplevel):
    def __init__(self, parent):
        super().__init__(parent)
        self.title("Редактор базы данных")
        self.geometry("1000x600")
        self.parent = parent

        ctk.set_appearance_mode("dark")

        self.all_records = []
        self.filtered_records = []
        self.selected_records = set()
   
        self.create_widgets()
        self.load_data()

        self.bind("<Control_L>", lambda e: setattr(self, 'ctrl_pressed', True))
        self.bind("<Control_R>", lambda e: setattr(self, 'ctrl_pressed', True))
        self.bind("<KeyRelease-Control_L>", lambda e: setattr(self, 'ctrl_pressed', False))
        self.bind("<KeyRelease-Control_R>", lambda e: setattr(self, 'ctrl_pressed', False))
        self.ctrl_pressed = False

    def create_widgets(self):

        search_frame = ctk.CTkFrame(self, height=60)
        search_frame.pack(fill="x", padx=20, pady=(10, 5))
        search_frame.pack_propagate(False)

        ctk.CTkLabel(
            search_frame, 
            text="Поиск:",
            font=("Arial", 12)
        ).pack(side="left", padx=(10, 5), pady=10)
        
        self.search_var = ctk.StringVar()
        self.search_var.trace("w", lambda *args: self.filter_table())
        self.search_entry = ctk.CTkEntry(
            search_frame,
            textvariable=self.search_var,
            placeholder_text="Введите текст для поиска по пути или объектам...",
            width=500
        )
        self.search_entry.pack(side="left", fill="x", expand=True, padx=5, pady=10)

        table_frame = ctk.CTkFrame(self)
        table_frame.pack(fill="both", expand=True, padx=20, pady=(0, 10))

        self.create_table_header(table_frame)

        self.records_scrollable = ctk.CTkScrollableFrame(
            table_frame,
            fg_color="#1e1e1e",
            scrollbar_button_color="#363636",
            scrollbar_button_hover_color="#4a4a4a"
        )
        self.records_scrollable.pack(fill="both", expand=True, padx=0, pady=0)

        self.records_container = ctk.CTkFrame(
            self.records_scrollable,
            fg_color="#1e1e1e"
        )
        self.records_container.pack(fill="both", expand=True, padx=0, pady=0)

        btn_frame = ctk.CTkFrame(self, height=60)
        btn_frame.pack(fill="x", padx=20, pady=(0, 10))
        btn_frame.pack_propagate(False)

        ctk.CTkButton(
            btn_frame,
            text="Удалить выбранные",
            fg_color="#d32f2f",
            hover_color="#b71c1c",
            width=150,
            command=self.delete_selected
        ).pack(side="right", padx=10, pady=10)
        
        ctk.CTkButton(
            btn_frame,
            text="Обновить",
            width=120,
            command=self.load_data
        ).pack(side="right", padx=10, pady=10)

        self.selection_count_label = ctk.CTkLabel(
            btn_frame,
            text="Выбрано: 0",
            font=("Arial", 11),
            text_color="green"
        )
        self.selection_count_label.pack(side="left", padx=20, pady=10)
    
    def create_table_header(self, parent_frame):
        header_frame = ctk.CTkFrame(
            parent_frame,
            fg_color="#363636",
            height=40
        )
        header_frame.pack(fill="x", padx=0, pady=(0, 1))
        header_frame.pack_propagate(False)

        ctk.CTkLabel(
            header_frame,
            text="ID",
            width=50,
            anchor="center",
            fg_color="transparent",
            text_color="white",
            font=("Arial", 12, "bold")
        ).pack(side="left", fill="y", padx=(10, 5))

        ctk.CTkLabel(
            header_frame,
            text="Полный путь к файлу",
            anchor="w",
            fg_color="transparent",
            text_color="white",
            font=("Arial", 12, "bold")
        ).pack(side="left", fill="both", expand=True, padx=5)

        ctk.CTkLabel(
            header_frame,
            text="Объекты",
            width=200,
            anchor="w",
            fg_color="transparent",
            text_color="white",
            font=("Arial", 12, "bold")
        ).pack(side="left", fill="y", padx=5)

        ctk.CTkLabel(
            header_frame,
            text="Дата обработки",
            width=150,
            anchor="center",
            fg_color="transparent",
            text_color="white",
            font=("Arial", 12, "bold")
        ).pack(side="left", fill="y", padx=(5, 10))
    
    def create_record_widget(self, record_data, index):
        record_id, filepath, objects, date = record_data

        bg_color = "#2b2b2b" if index % 2 == 0 else "#363636"
        hover_color = "#1f538d"  # Цвет при наведении
        selected_color = "#0d3b66"  # Цвет выделенной записи

        record_frame = ctk.CTkFrame(
            self.records_container,
            fg_color=bg_color,
            height=35
        )
        record_frame.pack(fill="x", padx=0, pady=(0, 1))
        record_frame.pack_propagate(False)

        record_frame.record_id = record_id
        record_frame.filepath = filepath
        record_frame.objects = objects
        record_frame.date = date
        record_frame.index = index
        record_frame.bg_color = bg_color

        ctk.CTkLabel(
            record_frame,
            text=str(record_id),
            width=50,
            anchor="center",
            fg_color="transparent",
            text_color="white"
        ).pack(side="left", fill="y", padx=(10, 5))

        path_label = ctk.CTkLabel(
            record_frame,
            text=filepath,
            anchor="w",
            fg_color="transparent",
            text_color="white",
            cursor="hand2"
        )
        path_label.pack(side="left", fill="both", expand=True, padx=5)

        objects_text = objects if objects else "Не обнаружены"
        display_objects = objects_text[:40] + ("..." if len(objects_text) > 40 else "")
        ctk.CTkLabel(
            record_frame,
            text=display_objects,
            width=200,
            anchor="w",
            fg_color="transparent",
            text_color="white"
        ).pack(side="left", fill="y", padx=5)

        ctk.CTkLabel(
            record_frame,
            text=date,
            width=150,
            anchor="center",
            fg_color="transparent",
            text_color="white"
        ).pack(side="left", fill="y", padx=(5, 10))

        def on_enter(e):
            if record_frame.record_id not in self.selected_records:
                for widget in record_frame.winfo_children():
                    if isinstance(widget, ctk.CTkLabel):
                        widget.configure(fg_color=hover_color)
                record_frame.configure(fg_color=hover_color)
        
        def on_leave(e):
            if record_frame.record_id not in self.selected_records:
                for widget in record_frame.winfo_children():
                    if isinstance(widget, ctk.CTkLabel):
                        widget.configure(fg_color="transparent")
                record_frame.configure(fg_color=record_frame.bg_color)
        
        def on_click(e):
            if not self.ctrl_pressed:
                self.clear_selection()
                self.selected_records.add(record_frame.record_id)
                self.select_record(record_frame, selected_color)
            else:
                if record_frame.record_id in self.selected_records:
                    self.selected_records.discard(record_frame.record_id)
                    self.deselect_record(record_frame)
                else:
                    self.selected_records.add(record_frame.record_id)
                    self.select_record(record_frame, selected_color)

            self.update_selection_count()

        for widget in record_frame.winfo_children():
            widget.bind("<Enter>", on_enter)
            widget.bind("<Leave>", on_leave)
            widget.bind("<Button-1>", on_click)
        
        record_frame.bind("<Enter>", on_enter)
        record_frame.bind("<Leave>", on_leave)
        record_frame.bind("<Button-1>", on_click)

        record_frame.bind("<Double-1>", lambda e: self.open_image(record_frame))

        if record_id in self.selected_records:
            self.select_record(record_frame, selected_color)
        
        return record_frame
    
    def select_record(self, record_frame, selected_color):
        for widget in record_frame.winfo_children():
            if isinstance(widget, ctk.CTkLabel):
                widget.configure(fg_color=selected_color)
        record_frame.configure(fg_color=selected_color)
    
    def deselect_record(self, record_frame):
        for widget in record_frame.winfo_children():
            if isinstance(widget, ctk.CTkLabel):
                widget.configure(fg_color="transparent")
        record_frame.configure(fg_color=record_frame.bg_color)
    
    def clear_selection(self):
        for record_frame in self.records_container.winfo_children():
            if hasattr(record_frame, 'record_id'):
                if record_frame.record_id in self.selected_records:
                    self.deselect_record(record_frame)
        self.selected_records.clear()
    
    def update_selection_count(self):
        count = len(self.selected_records)
        self.selection_count_label.configure(text=f"Выбрано: {count}")
    
    def open_image(self, record_frame):
        filepath = record_frame.filepath
        
        try:
            if Path(filepath).exists():
                import os
                os.startfile(filepath)

                if self.parent and hasattr(self.parent, 'add_log'):
                    self.parent.add_log(f"Открыт файл из редактора БД: {Path(filepath).name}")
            else:
                messagebox.showwarning("Файл не найден", f"Файл не существует:\n{filepath}")
                
        except Exception as e:
            messagebox.showerror("Ошибка", f"Не удалось открыть файл:\n{str(e)}")
            
            if self.parent and hasattr(self.parent, 'add_log'):
                self.parent.add_log(f"Ошибка открытия файла из редактора БД: {str(e)}")
    
    def load_data(self):
        for widget in self.records_container.winfo_children():
            widget.destroy()

        self.all_records = get_all_images()
        self.filtered_records = self.all_records.copy()

        for i, record in enumerate(self.filtered_records):
            self.create_record_widget(record, i)

        self.update_selection_count()
    
    def filter_table(self):
        search_term = self.search_var.get().lower().strip()

        for widget in self.records_container.winfo_children():
            widget.destroy()
        
        if not search_term:
            self.filtered_records = self.all_records.copy()
        else:
            self.filtered_records = [
                record for record in self.all_records
                if (search_term in str(record[1]).lower() or  # путь
                    search_term in str(record[2]).lower())     # объекты
            ]

        for i, record in enumerate(self.filtered_records):
            self.create_record_widget(record, i)

        self.update_selection_count()
    
    def delete_selected(self):
        if not self.selected_records:
            messagebox.showinfo("Информация", "Выберите записи для удаления")
            return
        
        confirm = messagebox.askyesno(
            "Подтверждение удаления",
            f"Вы уверены, что хотите удалить {len(self.selected_records)} записей?\n\n"
            "Это действие нельзя отменить!"
        )
        
        if confirm:
            deleted_count = 0
            for record_id in list(self.selected_records):
                try:
                    delete_record(record_id)
                    deleted_count += 1
                except Exception as e:
                    messagebox.showerror("Ошибка", f"Не удалось удалить запись {record_id}: {str(e)}")

            if self.parent and hasattr(self.parent, 'load_db_data'):
                self.parent.load_db_data()
            
            if self.parent and hasattr(self.parent, 'add_log'):
                self.parent.add_log(f"Удалено записей из редактора БД: {deleted_count}")

            self.selected_records.clear()

            self.load_data()
            
            messagebox.showinfo("Готово", f"Удалено записей: {deleted_count}")