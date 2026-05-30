import tkinter as tk
from tkinter import ttk, messagebox
import json
import os
from datetime import datetime, timedelta
from calendar_widget import CalendarWidget
from task_manager import TaskManager, PRIORITY_COLORS, STATUS_COLORS, STATUSES
from theme_manager import ThemeManager
from timer_widget import TimerWidget


class MainApp:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("To-Do List")
        self.root.geometry("1200x700")
        self.root.minsize(1000, 600)

        # Убираем стандартную рамку окна
        self.root.overrideredirect(True)

        # Инициализация компонентов
        self.theme_manager = ThemeManager()
        self.task_manager = TaskManager()
        self.current_view = "calendar"
        self.is_maximized = False

        self.setup_title_bar()
        self.setup_main_interface()
        self.apply_theme("light")

    def setup_title_bar(self):
        """Создание кастомной панели заголовка."""
        self.title_bar = tk.Frame(self.root, bg='#2c3e50', height=30)
        self.title_bar.pack(fill=tk.X, side=tk.TOP)
        self.title_bar.pack_propagate(False)

        # Заголовок окна
        title_label = tk.Label(self.title_bar, text="To-Do List",
                               bg='#2c3e50', fg='white', font=('Arial', 10))
        title_label.pack(side=tk.LEFT, padx=10)

        # Кнопки управления окном
        button_frame = tk.Frame(self.title_bar, bg='#2c3e50')
        button_frame.pack(side=tk.RIGHT)

        min_btn = tk.Button(button_frame, text="─", command=self.minimize_window,
                            bg='#2c3e50', fg='white', border=0, font=('Arial', 12),
                            width=3)
        min_btn.pack(side=tk.LEFT)

        max_btn = tk.Button(button_frame, text="□", command=self.toggle_maximize,
                            bg='#2c3e50', fg='white', border=0, font=('Arial', 12),
                            width=3)
        max_btn.pack(side=tk.LEFT)

        close_btn = tk.Button(button_frame, text="×", command=self.root.quit,
                              bg='#e74c3c', fg='white', border=0, font=('Arial', 12),
                              width=3)
        close_btn.pack(side=tk.LEFT)

        # Перетаскивание окна
        self.title_bar.bind('<Button-1>', self.get_pos)
        self.title_bar.bind('<B1-Motion>', self.move_window)
        title_label.bind('<Button-1>', self.get_pos)
        title_label.bind('<B1-Motion>', self.move_window)

    def minimize_window(self):
        """Сворачивание окна."""
        self.root.overrideredirect(False)
        self.root.iconify()
        self.root.after(100, lambda: self.root.overrideredirect(True))

    def get_pos(self, event):
        self.xwin = event.x
        self.ywin = event.y

    def move_window(self, event):
        self.root.geometry(f"+{event.x_root - self.xwin}+{event.y_root - self.ywin}")

    def toggle_maximize(self):
        """Развернуть/восстановить окно (корректно для Windows)."""
        if self.is_maximized:
            self.root.geometry("1200x700+100+100")
            self.is_maximized = False
        else:
            # Получаем размеры экрана
            w = self.root.winfo_screenwidth()
            h = self.root.winfo_screenheight()
            self.root.geometry(f"{w}x{h}+0+0")
            self.is_maximized = True

    def setup_main_interface(self):
        """Настройка основного интерфейса."""
        main_container = tk.Frame(self.root)
        main_container.pack(fill=tk.BOTH, expand=True)

        # Боковая панель
        self.setup_sidebar(main_container)

        # Основная область контента
        self.content_area = tk.Frame(main_container, bg='white')
        self.content_area.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=5, pady=5)

        # Инициализация календаря по умолчанию
        self.show_calendar()

    def setup_sidebar(self, parent):
        """Создание боковой панели навигации."""
        sidebar = tk.Frame(parent, bg='#34495e', width=200)
        sidebar.pack(side=tk.LEFT, fill=tk.Y)
        sidebar.pack_propagate(False)

        # Заголовок
        sidebar_title = tk.Label(sidebar, text="Меню", bg='#2c3e50', fg='white',
                                 font=('Arial', 12, 'bold'), pady=10)
        sidebar_title.pack(fill=tk.X)

        # Кнопки навигации
        nav_buttons = [
            ("📅 Календарь", self.show_calendar),
            ("✅ Список задач", self.show_task_list),
            ("📋 История", self.show_history),
            ("🍅 Pomodoro", self.show_pomodoro),
            ("⏱️ Секундомер", self.show_stopwatch),
            ("🎨 Темы", self.show_themes),
        ]

        for text, command in nav_buttons:
            btn = tk.Button(sidebar, text=text, command=command,
                            bg='#34495e', fg='white', font=('Arial', 10),
                            anchor='w', padx=20, pady=8, border=0, width=15)
            btn.pack(fill=tk.X, padx=5, pady=2)
            btn.bind("<Enter>", lambda e, b=btn: b.config(bg='#4a69bd'))
            btn.bind("<Leave>", lambda e, b=btn: b.config(bg='#34495e'))

        # Разделитель
        tk.Frame(sidebar, bg='#4a69bd', height=2).pack(fill=tk.X, padx=10, pady=10)

        # Экспорт/Импорт
        export_btn = tk.Button(sidebar, text="📤 Экспорт",
                               command=self.task_manager.export_tasks,
                               bg='#34495e', fg='white', font=('Arial', 9),
                               anchor='w', padx=20, pady=6, border=0, width=15)
        export_btn.pack(fill=tk.X, padx=5, pady=2)
        export_btn.bind("<Enter>", lambda e, b=export_btn: b.config(bg='#4a69bd'))
        export_btn.bind("<Leave>", lambda e, b=export_btn: b.config(bg='#34495e'))

        import_btn = tk.Button(sidebar, text="📥 Импорт",
                               command=self.do_import,
                               bg='#34495e', fg='white', font=('Arial', 9),
                               anchor='w', padx=20, pady=6, border=0, width=15)
        import_btn.pack(fill=tk.X, padx=5, pady=2)
        import_btn.bind("<Enter>", lambda e, b=import_btn: b.config(bg='#4a69bd'))
        import_btn.bind("<Leave>", lambda e, b=import_btn: b.config(bg='#34495e'))

    def do_import(self):
        """Импорт задач и обновление текущего вида."""
        self.task_manager.import_tasks()
        if self.current_view == "tasks":
            self.show_task_list()
        elif self.current_view == "calendar":
            self.show_calendar()

    def clear_content_area(self):
        for widget in self.content_area.winfo_children():
            widget.destroy()

    # === КАЛЕНДАРЬ ===
    def show_calendar(self):
        self.clear_content_area()
        self.current_view = "calendar"
        self.calendar = CalendarWidget(self.content_area, self.task_manager)

    # === СПИСОК ЗАДАЧ С ФИЛЬТРАЦИЕЙ ===
    def show_task_list(self):
        self.clear_content_area()
        self.current_view = "tasks"

        # Заголовок
        header = tk.Frame(self.content_area, bg='white')
        header.pack(fill=tk.X, padx=20, pady=10)

        tk.Label(header, text="Все задачи", font=('Arial', 16, 'bold'),
                 bg='white').pack(side=tk.LEFT)

        tk.Button(header, text="+ Добавить задачу",
                  command=self.add_task_from_list, bg='#27ae60', fg='white',
                  font=('Arial', 10), padx=15, pady=5).pack(side=tk.RIGHT)

        # Панель фильтров
        filter_frame = tk.Frame(self.content_area, bg='#ecf0f1', pady=8)
        filter_frame.pack(fill=tk.X, padx=20)

        tk.Label(filter_frame, text="Статус:", bg='#ecf0f1',
                 font=('Arial', 9)).pack(side=tk.LEFT, padx=(10, 5))
        self.status_filter_var = tk.StringVar(value="Все")
        status_combo = ttk.Combobox(filter_frame, textvariable=self.status_filter_var,
                                    values=["Все"] + STATUSES, state="readonly", width=14)
        status_combo.pack(side=tk.LEFT, padx=5)
        status_combo.bind("<<ComboboxSelected>>", lambda e: self.refresh_task_list())

        tk.Label(filter_frame, text="Приоритет:", bg='#ecf0f1',
                 font=('Arial', 9)).pack(side=tk.LEFT, padx=(15, 5))
        self.priority_filter_var = tk.StringVar(value="Все")
        priority_combo = ttk.Combobox(filter_frame, textvariable=self.priority_filter_var,
                                      values=["Все", "Высокий", "Средний", "Низкий"],
                                      state="readonly", width=12)
        priority_combo.pack(side=tk.LEFT, padx=5)
        priority_combo.bind("<<ComboboxSelected>>", lambda e: self.refresh_task_list())

        tk.Label(filter_frame, text="Сортировка:", bg='#ecf0f1',
                 font=('Arial', 9)).pack(side=tk.LEFT, padx=(15, 5))
        self.sort_var = tk.StringVar(value="date")
        sort_combo = ttk.Combobox(filter_frame, textvariable=self.sort_var,
                                  values=["date", "priority", "title"],
                                  state="readonly", width=10)
        sort_combo.pack(side=tk.LEFT, padx=5)
        sort_combo.bind("<<ComboboxSelected>>", lambda e: self.refresh_task_list())

        # Скроллируемый список задач
        canvas = tk.Canvas(self.content_area, bg='white', highlightthickness=0)
        scrollbar = ttk.Scrollbar(self.content_area, orient="vertical",
                                  command=canvas.yview)
        self.task_list_frame = tk.Frame(canvas, bg='white')

        self.task_list_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )
        canvas.create_window((0, 0), window=self.task_list_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)

        canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=20, pady=10)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        # Привязка прокрутки колёсиком
        canvas.bind_all("<MouseWheel>",
                        lambda e: canvas.yview_scroll(int(-1 * (e.delta / 120)), "units"))

        self.refresh_task_list()

    def refresh_task_list(self):
        """Обновление списка задач с учётом фильтров."""
        for widget in self.task_list_frame.winfo_children():
            widget.destroy()

        status_f = getattr(self, 'status_filter_var', None)
        priority_f = getattr(self, 'priority_filter_var', None)
        sort_f = getattr(self, 'sort_var', None)

        tasks = self.task_manager.get_all_tasks(
            status_filter=status_f.get() if status_f else None,
            priority_filter=priority_f.get() if priority_f else None,
            sort_by=sort_f.get() if sort_f else "date"
        )

        if not tasks:
            tk.Label(self.task_list_frame, text="Нет задач",
                     font=('Arial', 12), bg='white', fg='#999').pack(pady=30)
            return

        for task in tasks:
            self._draw_task_card(task)

    def _draw_task_card(self, task):
        """Отрисовка карточки задачи в списке."""
        priority_color = PRIORITY_COLORS.get(task.get('priority', 'Средний'), '#3498db')
        status = task.get('status', 'Не выполнена')
        status_color = STATUS_COLORS.get(status, '#3498db')
        is_done = status in ('Выполнена', 'Отменена')

        card = tk.Frame(self.task_list_frame, bg='#f8f9fa', relief='ridge', bd=1)
        card.pack(fill=tk.X, pady=3, padx=5)

        # Индикатор приоритета (цветная полоска слева)
        tk.Frame(card, bg=priority_color, width=5).pack(side=tk.LEFT, fill=tk.Y)

        # Содержимое
        content = tk.Frame(card, bg='#f8f9fa')
        content.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=10, pady=8)

        title_font = ('Arial', 10, 'bold overstrike') if is_done else ('Arial', 10, 'bold')
        title_fg = '#999' if is_done else '#2c3e50'
        tk.Label(content, text=task['title'], bg='#f8f9fa',
                 font=title_font, fg=title_fg).pack(anchor='w')

        if task.get('description'):
            tk.Label(content, text=task['description'], bg='#f8f9fa',
                     font=('Arial', 8), wraplength=500, justify='left',
                     fg='#666').pack(anchor='w')

        info_text = (f"📅 {task['date']} ⏰ {task['time']}  |  "
                     f"Приоритет: {task.get('priority', '—')}  |  "
                     f"Статус: {status}")
        tk.Label(content, text=info_text, bg='#f8f9fa',
                 font=('Arial', 8), fg='#888').pack(anchor='w', pady=(3, 0))

        # Кнопки действий
        actions = tk.Frame(card, bg='#f8f9fa')
        actions.pack(side=tk.RIGHT, padx=10, pady=5)

        # Кнопка смены статуса
        if status == 'Не выполнена':
            tk.Button(actions, text="✓", width=3,
                      command=lambda t=task: self._change_task_status(t, 'Выполнена'),
                      bg='#27ae60', fg='white', font=('Arial', 9)).pack(pady=1)
            tk.Button(actions, text="⏸", width=3,
                      command=lambda t=task: self._change_task_status(t, 'Отложена'),
                      bg='#f39c12', fg='white', font=('Arial', 9)).pack(pady=1)
        elif status == 'Отложена':
            tk.Button(actions, text="▶", width=3,
                      command=lambda t=task: self._change_task_status(t, 'Не выполнена'),
                      bg='#3498db', fg='white', font=('Arial', 9)).pack(pady=1)
        elif status == 'Выполнена':
            tk.Button(actions, text="↩", width=3,
                      command=lambda t=task: self._change_task_status(t, 'Не выполнена'),
                      bg='#3498db', fg='white', font=('Arial', 9)).pack(pady=1)

        # Редактирование и удаление
        tk.Button(actions, text="✎", width=3,
                  command=lambda t=task: self._edit_task(t),
                  bg='#3498db', fg='white', font=('Arial', 9)).pack(pady=1)
        tk.Button(actions, text="✕", width=3,
                  command=lambda t=task: self._delete_task(t),
                  bg='#e74c3c', fg='white', font=('Arial', 9)).pack(pady=1)

    def _change_task_status(self, task, new_status):
        self.task_manager.change_status(task['id'], new_status)
        self.refresh_task_list()

    def _edit_task(self, task):
        self.task_manager.edit_task_dialog(task)
        self.root.after(500, self.refresh_task_list)

    def _delete_task(self, task):
        if messagebox.askyesno("Подтверждение", f"Удалить задачу \"{task['title']}\"?"):
            self.task_manager.delete_task(task)
            self.refresh_task_list()

    def add_task_from_list(self):
        self.task_manager.add_task_dialog()
        self.root.after(500, self.refresh_task_list)

    # === ИСТОРИЯ ===
    def show_history(self):
        self.clear_content_area()
        self.current_view = "history"

        tk.Label(self.content_area, text="📋 История выполненных задач",
                 font=('Arial', 16, 'bold'), bg='white').pack(pady=15)

        # Скроллируемый список
        canvas = tk.Canvas(self.content_area, bg='white', highlightthickness=0)
        scrollbar = ttk.Scrollbar(self.content_area, orient="vertical",
                                  command=canvas.yview)
        history_frame = tk.Frame(canvas, bg='white')

        history_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )
        canvas.create_window((0, 0), window=history_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)

        canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=20, pady=10)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        tasks = self.task_manager.get_completed_tasks()

        if not tasks:
            tk.Label(history_frame, text="История пуста",
                     font=('Arial', 12), bg='white', fg='#999').pack(pady=30)
            return

        for task in tasks:
            status = task.get('status', '—')
            status_color = STATUS_COLORS.get(status, '#95a5a6')

            card = tk.Frame(history_frame, bg='#f8f9fa', relief='ridge', bd=1)
            card.pack(fill=tk.X, pady=2, padx=5)

            tk.Frame(card, bg=status_color, width=5).pack(side=tk.LEFT, fill=tk.Y)

            content = tk.Frame(card, bg='#f8f9fa')
            content.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=10, pady=5)

            tk.Label(content, text=task['title'], bg='#f8f9fa',
                     font=('Arial', 10, 'bold overstrike'), fg='#999').pack(anchor='w')

            completed_at = task.get('completed_at', task.get('updated_at', '—'))
            if completed_at != '—':
                try:
                    dt = datetime.fromisoformat(completed_at)
                    completed_at = dt.strftime('%Y-%m-%d %H:%M')
                except (ValueError, TypeError):
                    pass

            info = f"📅 {task['date']} | Статус: {status} | Завершено: {completed_at}"
            tk.Label(content, text=info, bg='#f8f9fa', font=('Arial', 8),
                     fg='#888').pack(anchor='w')

    # === POMODORO ===
    def show_pomodoro(self):
        self.clear_content_area()
        self.current_view = "pomodoro"
        self.timer = TimerWidget(self.content_area, mode="pomodoro")

    # === СЕКУНДОМЕР ===
    def show_stopwatch(self):
        self.clear_content_area()
        self.current_view = "stopwatch"
        self.timer = TimerWidget(self.content_area, mode="stopwatch")

    # === ТЕМЫ ===
    def show_themes(self):
        self.clear_content_area()
        self.current_view = "themes"

        tk.Label(self.content_area, text="🎨 Выбор темы оформления",
                 font=('Arial', 16, 'bold'), bg='white').pack(pady=20)

        themes_frame = tk.Frame(self.content_area, bg='white')
        themes_frame.pack(expand=True)

        themes = [
            ("Светлая", "light"),
            ("Тёмная", "dark"),
            ("Синяя", "blue"),
            ("Зелёная", "green")
        ]

        for theme_name, theme_id in themes:
            btn = tk.Button(themes_frame, text=theme_name,
                            command=lambda tid=theme_id: self.apply_theme(tid),
                            font=('Arial', 12), width=15, height=2,
                            bg='#3498db', fg='white')
            btn.pack(pady=10)

    def apply_theme(self, theme_name):
        self.theme_manager.apply_theme(theme_name, self.root, self.title_bar)

    def run(self):
        self.root.mainloop()


if __name__ == "__main__":
    app = MainApp()
    app.run()
