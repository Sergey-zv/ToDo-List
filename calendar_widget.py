import tkinter as tk
from tkinter import ttk
from datetime import datetime, timedelta
from task_manager import PRIORITY_COLORS, STATUS_COLORS

class CalendarWidget:
    def __init__(self, parent, task_manager):
        self.parent = parent
        self.task_manager = task_manager
        self.current_date = datetime.now()
        self.setup_calendar()
        
    def setup_calendar(self):
        # Панель навигации
        self.setup_navigation()
        
        # Отображение недели
        self.week_frame = tk.Frame(self.parent, bg='white')
        self.week_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)
        
        self.draw_week()
        
    def setup_navigation(self):
        nav_frame = tk.Frame(self.parent, bg='white', height=50)
        nav_frame.pack(fill=tk.X, padx=20, pady=10)
        nav_frame.pack_propagate(False)
        
        # Кнопки навигации
        tk.Button(nav_frame, text="◀", command=self.prev_week,
                 font=('Arial', 12), bg='#3498db', fg='white').pack(side=tk.LEFT, padx=5)
        
        tk.Button(nav_frame, text="▶", command=self.next_week,
                 font=('Arial', 12), bg='#3498db', fg='white').pack(side=tk.LEFT, padx=5)
        
        tk.Button(nav_frame, text="Сегодня", command=self.go_today,
                 font=('Arial', 10), bg='#27ae60', fg='white').pack(side=tk.LEFT, padx=20)
        
        # Текущий период
        self.period_label = tk.Label(nav_frame, font=('Arial', 12, 'bold'), bg='white')
        self.period_label.pack(side=tk.LEFT, padx=20)
        
        # Кнопка добавления задачи
        tk.Button(nav_frame, text="+ Добавить задачу", command=self.task_manager.add_task_dialog,
                 font=('Arial', 10), bg='#e67e22', fg='white').pack(side=tk.RIGHT)
        
        self.update_period_label()
        
    def update_period_label(self):
        start_of_week = self.current_date - timedelta(days=self.current_date.weekday())
        end_of_week = start_of_week + timedelta(days=6)
        
        month_names = ['Январь', 'Февраль', 'Март', 'Апрель', 'Май', 'Июнь',
                      'Июль', 'Август', 'Сентябрь', 'Октябрь', 'Ноябрь', 'Декабрь']
        
        if start_of_week.month == end_of_week.month:
            period_text = f"{month_names[start_of_week.month-1]} {start_of_week.year}"
        else:
            period_text = f"{month_names[start_of_week.month-1]} - {month_names[end_of_week.month-1]} {start_of_week.year}"
            
        self.period_label.config(text=period_text)
        
    def draw_week(self):
        # Очищаем предыдущее отображение
        for widget in self.week_frame.winfo_children():
            widget.destroy()
            
        # Заголовки дней недели
        days = ['Пн', 'Вт', 'Ср', 'Чт', 'Пт', 'Сб', 'Вс']
        for i, day in enumerate(days):
            day_header = tk.Frame(self.week_frame, bg='#34495e', height=30)
            day_header.grid(row=0, column=i, sticky='ew', padx=1, pady=(0,1))
            day_header.grid_propagate(False)
            
            tk.Label(day_header, text=day, bg='#34495e', fg='white',
                    font=('Arial', 10, 'bold')).pack(expand=True)
            
        # Содержимое дней
        start_of_week = self.current_date - timedelta(days=self.current_date.weekday())
        
        for i in range(7):
            current_day = start_of_week + timedelta(days=i)
            self.draw_day(current_day, i)
            
        # Настраиваем равномерное распределение колонок
        for i in range(7):
            self.week_frame.columnconfigure(i, weight=1)
        self.week_frame.rowconfigure(1, weight=1)
        
    def draw_day(self, date, column):
        day_frame = tk.Frame(self.week_frame, bg='#ecf0f1', relief='ridge', bd=1)
        day_frame.grid(row=1, column=column, sticky='nsew', padx=1, pady=1)
        
        # Заголовок дня с датой
        day_header = tk.Frame(day_frame, bg='#bdc3c7', height=30)
        day_header.pack(fill=tk.X)
        day_header.pack_propagate(False)
        
        day_text = f"{date.day}"
        if date.date() == datetime.now().date():
            day_text += " • Сегодня"
            
        tk.Label(day_header, text=day_text, bg='#bdc3c7',
                font=('Arial', 10, 'bold')).pack(expand=True)
        
        # Область для задач
        tasks_frame = tk.Frame(day_frame, bg='#ecf0f1')
        tasks_frame.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        # Получаем задачи для этого дня
        day_tasks = self.task_manager.get_tasks_for_date(date.strftime('%Y-%m-%d'))
        
        for task in day_tasks:
            priority = task.get('priority', 'Средний')
            status = task.get('status', 'Не выполнена')
            bg_color = PRIORITY_COLORS.get(priority, '#3498db')
            is_done = status in ('Выполнена', 'Отменена')
            fg_color = '#ccc' if is_done else 'white'
            title_text = f"⏰ {task['time']} - {task['title']}"
            if is_done:
                title_text = f"✓ {task['title']}"

            task_label = tk.Label(tasks_frame, text=title_text,
                                bg=bg_color, fg=fg_color, font=('Arial', 8),
                                wraplength=120, justify='left')
            task_label.pack(fill=tk.X, pady=1)
            task_label.bind("<Button-1>", lambda e, t=task: self.task_manager.edit_task_dialog(t))
            
        # Кнопка добавления задачи
        add_btn = tk.Button(day_frame, text="+", command=lambda d=date: self.add_task_to_day(d),
                          bg='#27ae60', fg='white', font=('Arial', 8), width=3)
        add_btn.pack(side=tk.BOTTOM, anchor='se', pady=5)
        
    def add_task_to_day(self, date):
        self.task_manager.add_task_dialog(prefill_date=date.strftime('%Y-%m-%d'))
        self.refresh_calendar()
        
    def prev_week(self):
        self.current_date -= timedelta(days=7)
        self.update_period_label()
        self.refresh_calendar()
        
    def next_week(self):
        self.current_date += timedelta(days=7)
        self.update_period_label()
        self.refresh_calendar()
        
    def go_today(self):
        self.current_date = datetime.now()
        self.update_period_label()
        self.refresh_calendar()
        
    def refresh_calendar(self):
        self.draw_week()