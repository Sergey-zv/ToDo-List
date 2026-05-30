import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import json
import os
import shutil
import logging
from datetime import datetime

# Настройка логирования
LOG_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data")
if not os.path.exists(LOG_DIR):
    os.makedirs(LOG_DIR)

logging.basicConfig(
    filename=os.path.join(LOG_DIR, "error.log"),
    level=logging.ERROR,
    format="%(asctime)s - %(levelname)s - %(message)s",
    encoding="utf-8"
)
logger = logging.getLogger(__name__)

# Константы
PRIORITIES = ["Высокий", "Средний", "Низкий"]
STATUSES = ["Не выполнена", "Выполнена", "Отложена", "Отменена"]

PRIORITY_COLORS = {
    "Высокий": "#e74c3c",
    "Средний": "#f39c12",
    "Низкий": "#3498db"
}

STATUS_COLORS = {
    "Не выполнена": "#3498db",
    "Выполнена": "#27ae60",
    "Отложена": "#f39c12",
    "Отменена": "#95a5a6"
}


class TaskManager:
    def __init__(self):
        self.data_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data")
        self.data_file = os.path.join(self.data_dir, "tasks.json")
        self.backup_file = os.path.join(self.data_dir, "tasks.json.bak")
        self.tasks = self.load_tasks()

    def load_tasks(self):
        """Загрузка задач из JSON-файла с восстановлением из бэкапа при ошибке."""
        if not os.path.exists(self.data_dir):
            os.makedirs(self.data_dir)

        if os.path.exists(self.data_file):
            try:
                with open(self.data_file, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                # Миграция: добавляем поля priority и status если их нет
                for task in data:
                    if 'priority' not in task:
                        task['priority'] = 'Средний'
                    if 'status' not in task:
                        task['status'] = 'Не выполнена'
                return data
            except (json.JSONDecodeError, IOError) as e:
                logger.error(f"Ошибка чтения {self.data_file}: {e}")
                return self._restore_from_backup()
        return []

    def _restore_from_backup(self):
        """Восстановление данных из резервной копии."""
        if os.path.exists(self.backup_file):
            try:
                shutil.copy2(self.backup_file, self.data_file)
                with open(self.data_file, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                logger.error("Данные восстановлены из резервной копии")
                return data
            except (json.JSONDecodeError, IOError) as e:
                logger.error(f"Ошибка восстановления из бэкапа: {e}")
        return []

    def save_tasks(self):
        """Сохранение задач с автоматическим резервным копированием."""
        try:
            if os.path.exists(self.data_file):
                shutil.copy2(self.data_file, self.backup_file)

            with open(self.data_file, 'w', encoding='utf-8') as f:
                json.dump(self.tasks, f, ensure_ascii=False, indent=2)
        except IOError as e:
            logger.error(f"Ошибка сохранения задач: {e}")
            messagebox.showerror("Ошибка", f"Не удалось сохранить данные: {e}")

    def _next_id(self):
        """Генерация уникального ID для новой задачи."""
        if not self.tasks:
            return 1
        return max(t['id'] for t in self.tasks) + 1

    def add_task(self, title, description, date, time, priority="Средний"):
        """Добавление новой задачи."""
        task = {
            'id': self._next_id(),
            'title': title,
            'description': description,
            'date': date,
            'time': time,
            'priority': priority,
            'status': 'Не выполнена',
            'created_at': datetime.now().isoformat()
        }
        self.tasks.append(task)
        self.save_tasks()
        return task

    def update_task(self, task_id, title, description, date, time, priority="Средний"):
        """Обновление существующей задачи."""
        for task in self.tasks:
            if task['id'] == task_id:
                task.update({
                    'title': title,
                    'description': description,
                    'date': date,
                    'time': time,
                    'priority': priority,
                    'updated_at': datetime.now().isoformat()
                })
                self.save_tasks()
                return task
        return None

    def change_status(self, task_id, new_status):
        """Смена статуса задачи."""
        for task in self.tasks:
            if task['id'] == task_id:
                task['status'] = new_status
                task['updated_at'] = datetime.now().isoformat()
                if new_status == 'Выполнена':
                    task['completed_at'] = datetime.now().isoformat()
                self.save_tasks()
                return task
        return None

    def delete_task(self, task_to_delete):
        """Удаление задачи."""
        self.tasks = [t for t in self.tasks if t['id'] != task_to_delete['id']]
        self.save_tasks()

    def get_tasks_for_date(self, date):
        """Получение задач для конкретной даты."""
        return [t for t in self.tasks if t['date'] == date]

    def get_all_tasks(self, status_filter=None, priority_filter=None,
                      sort_by="date"):
        """Получение всех задач с фильтрацией и сортировкой."""
        result = list(self.tasks)

        if status_filter and status_filter != "Все":
            result = [t for t in result if t.get('status') == status_filter]

        if priority_filter and priority_filter != "Все":
            result = [t for t in result if t.get('priority') == priority_filter]

        priority_order = {"Высокий": 0, "Средний": 1, "Низкий": 2}

        if sort_by == "date":
            result.sort(key=lambda x: (x['date'], x['time']))
        elif sort_by == "priority":
            result.sort(key=lambda x: priority_order.get(
                x.get('priority', 'Средний'), 1))
        elif sort_by == "title":
            result.sort(key=lambda x: x['title'].lower())

        return result

    def get_completed_tasks(self):
        """Получение завершённых и отменённых задач (история)."""
        return sorted(
            [t for t in self.tasks if t.get('status') in ('Выполнена', 'Отменена')],
            key=lambda x: x.get('completed_at', x.get('updated_at', '')),
            reverse=True
        )

    def export_tasks(self):
        """Экспорт задач в файл."""
        filepath = filedialog.asksaveasfilename(
            title="Экспорт задач",
            defaultextension=".json",
            filetypes=[("JSON файлы", "*.json"), ("Все файлы", "*.*")]
        )
        if filepath:
            try:
                with open(filepath, 'w', encoding='utf-8') as f:
                    json.dump(self.tasks, f, ensure_ascii=False, indent=2)
                messagebox.showinfo("Экспорт", f"Задачи экспортированы: {filepath}")
            except IOError as e:
                logger.error(f"Ошибка экспорта: {e}")
                messagebox.showerror("Ошибка", f"Не удалось экспортировать: {e}")

    def import_tasks(self):
        """Импорт задач из файла."""
        filepath = filedialog.askopenfilename(
            title="Импорт задач",
            filetypes=[("JSON файлы", "*.json"), ("Все файлы", "*.*")]
        )
        if filepath:
            try:
                with open(filepath, 'r', encoding='utf-8') as f:
                    imported = json.load(f)
                if not isinstance(imported, list):
                    raise ValueError("Некорректный формат файла")
                count = 0
                for item in imported:
                    if 'title' in item and 'date' in item:
                        item['id'] = self._next_id()
                        if 'priority' not in item:
                            item['priority'] = 'Средний'
                        if 'status' not in item:
                            item['status'] = 'Не выполнена'
                        self.tasks.append(item)
                        count += 1
                self.save_tasks()
                messagebox.showinfo("Импорт", f"Импортировано задач: {count}")
            except (json.JSONDecodeError, ValueError, IOError) as e:
                logger.error(f"Ошибка импорта: {e}")
                messagebox.showerror("Ошибка", f"Не удалось импортировать: {e}")

    def add_task_dialog(self, prefill_date=None):
        """Открыть диалог добавления задачи."""
        TaskDialog(self, prefill_date)

    def edit_task_dialog(self, task):
        """Открыть диалог редактирования задачи."""
        TaskDialog(self, task=task)


class TaskDialog(tk.Toplevel):
    """Диалоговое окно создания/редактирования задачи."""

    def __init__(self, task_manager, prefill_date=None, task=None):
        super().__init__()
        self.task_manager = task_manager
        self.task = task

        title_text = "Редактирование задачи" if task else "Новая задача"
        self.title(title_text)
        self.geometry("450x400")
        self.resizable(False, False)
        self.grab_set()

        self.setup_ui(prefill_date)

    def setup_ui(self, prefill_date):
        main_frame = tk.Frame(self, padx=20, pady=20)
        main_frame.pack(fill=tk.BOTH, expand=True)

        # Название
        tk.Label(main_frame, text="Название:", font=('Arial', 10)).grid(
            row=0, column=0, sticky='w', pady=5)
        self.title_entry = tk.Entry(main_frame, width=40, font=('Arial', 10))
        self.title_entry.grid(row=0, column=1, sticky='ew', pady=5, padx=(10, 0))

        # Описание
        tk.Label(main_frame, text="Описание:", font=('Arial', 10)).grid(
            row=1, column=0, sticky='nw', pady=5)
        self.desc_text = tk.Text(main_frame, width=40, height=4, font=('Arial', 10))
        self.desc_text.grid(row=1, column=1, sticky='ew', pady=5, padx=(10, 0))

        # Дата
        tk.Label(main_frame, text="Дата (ГГГГ-ММ-ДД):", font=('Arial', 10)).grid(
            row=2, column=0, sticky='w', pady=5)
        self.date_entry = tk.Entry(main_frame, width=15, font=('Arial', 10))
        self.date_entry.grid(row=2, column=1, sticky='w', pady=5, padx=(10, 0))

        # Время
        tk.Label(main_frame, text="Время (ЧЧ:ММ):", font=('Arial', 10)).grid(
            row=3, column=0, sticky='w', pady=5)
        self.time_entry = tk.Entry(main_frame, width=15, font=('Arial', 10))
        self.time_entry.grid(row=3, column=1, sticky='w', pady=5, padx=(10, 0))

        # Приоритет
        tk.Label(main_frame, text="Приоритет:", font=('Arial', 10)).grid(
            row=4, column=0, sticky='w', pady=5)
        self.priority_var = tk.StringVar(value="Средний")
        self.priority_combo = ttk.Combobox(
            main_frame, textvariable=self.priority_var,
            values=PRIORITIES, state="readonly", width=13, font=('Arial', 10))
        self.priority_combo.grid(row=4, column=1, sticky='w', pady=5, padx=(10, 0))

        # Заполнение полей
        if self.task:
            self.title_entry.insert(0, self.task['title'])
            self.desc_text.insert('1.0', self.task.get('description', ''))
            self.date_entry.insert(0, self.task['date'])
            self.time_entry.insert(0, self.task['time'])
            self.priority_var.set(self.task.get('priority', 'Средний'))
        elif prefill_date:
            self.date_entry.insert(0, prefill_date)
            self.time_entry.insert(0, "12:00")
        else:
            self.date_entry.insert(0, datetime.now().strftime('%Y-%m-%d'))
            self.time_entry.insert(0, "12:00")

        # Кнопки
        button_frame = tk.Frame(main_frame)
        button_frame.grid(row=5, column=0, columnspan=2, pady=20)

        tk.Button(button_frame, text="Сохранить", command=self.save_task,
                  bg='#27ae60', fg='white', font=('Arial', 10),
                  padx=15).pack(side=tk.LEFT, padx=5)

        if self.task:
            tk.Button(button_frame, text="Удалить", command=self.delete_task,
                      bg='#e74c3c', fg='white', font=('Arial', 10),
                      padx=15).pack(side=tk.LEFT, padx=5)

        tk.Button(button_frame, text="Отмена", command=self.destroy,
                  bg='#95a5a6', fg='white', font=('Arial', 10),
                  padx=15).pack(side=tk.LEFT, padx=5)

        main_frame.columnconfigure(1, weight=1)

    def _validate_date(self, date_str):
        """Валидация формата даты YYYY-MM-DD."""
        try:
            datetime.strptime(date_str, '%Y-%m-%d')
            return True
        except ValueError:
            return False

    def _validate_time(self, time_str):
        """Валидация формата времени HH:MM."""
        try:
            datetime.strptime(time_str, '%H:%M')
            return True
        except ValueError:
            return False

    def save_task(self):
        title = self.title_entry.get().strip()
        description = self.desc_text.get('1.0', tk.END).strip()
        date = self.date_entry.get().strip()
        time_val = self.time_entry.get().strip()
        priority = self.priority_var.get()

        # Валидация
        if not title:
            messagebox.showerror("Ошибка", "Введите название задачи", parent=self)
            return
        if not date:
            messagebox.showerror("Ошибка", "Введите дату", parent=self)
            return
        if not self._validate_date(date):
            messagebox.showerror("Ошибка",
                                 "Некорректный формат даты.\nИспользуйте ГГГГ-ММ-ДД "
                                 "(например, 2025-03-15)",
                                 parent=self)
            return
        if time_val and not self._validate_time(time_val):
            messagebox.showerror("Ошибка",
                                 "Некорректный формат времени.\nИспользуйте ЧЧ:ММ "
                                 "(например, 14:30)",
                                 parent=self)
            return
        if not time_val:
            time_val = "12:00"

        if self.task:
            self.task_manager.update_task(
                self.task['id'], title, description, date, time_val, priority)
            messagebox.showinfo("Успешно", "Задача обновлена", parent=self)
        else:
            self.task_manager.add_task(title, description, date, time_val, priority)
            messagebox.showinfo("Успешно", "Задача добавлена", parent=self)

        self.destroy()

    def delete_task(self):
        if messagebox.askyesno("Подтверждение", "Удалить эту задачу?", parent=self):
            self.task_manager.delete_task(self.task)
            self.destroy()
