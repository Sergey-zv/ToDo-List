import tkinter as tk
from datetime import datetime, timedelta

class TimerWidget:
    def __init__(self, parent, mode="pomodoro"):
        self.parent = parent
        self.mode = mode
        self.is_running = False
        self.start_time = None
        self.elapsed_time = 0
        
        if mode == "pomodoro":
            self.setup_pomodoro()
        else:
            self.setup_stopwatch()
            
    def setup_pomodoro(self):
        main_frame = tk.Frame(self.parent, bg='white')
        main_frame.pack(expand=True, fill=tk.BOTH, padx=50, pady=50)
        
        tk.Label(main_frame, text="🍅 Pomodoro Таймер", 
                font=('Arial', 20, 'bold'), bg='white').pack(pady=20)
        
        self.time_label = tk.Label(main_frame, text="25:00", 
                                  font=('Arial', 48, 'bold'), bg='white', fg='#e74c3c')
        self.time_label.pack(pady=30)
        
        # Управление временем
        time_frame = tk.Frame(main_frame, bg='white')
        time_frame.pack(pady=20)
        
        tk.Button(time_frame, text="25 мин", command=lambda: self.set_time(25),
                 font=('Arial', 12), bg='#3498db', fg='white').pack(side=tk.LEFT, padx=5)
        
        tk.Button(time_frame, text="15 мин", command=lambda: self.set_time(15), 
                 font=('Arial', 12), bg='#3498db', fg='white').pack(side=tk.LEFT, padx=5)
        
        tk.Button(time_frame, text="5 мин", command=lambda: self.set_time(5),
                 font=('Arial', 12), bg='#3498db', fg='white').pack(side=tk.LEFT, padx=5)
        
        # Кнопки управления
        button_frame = tk.Frame(main_frame, bg='white')
        button_frame.pack(pady=30)
        
        self.start_btn = tk.Button(button_frame, text="Старт", command=self.start_timer,
                                  font=('Arial', 14), bg='#27ae60', fg='white', width=10)
        self.start_btn.pack(side=tk.LEFT, padx=10)
        
        tk.Button(button_frame, text="Стоп", command=self.stop_timer,
                 font=('Arial', 14), bg='#e74c3c', fg='white', width=10).pack(side=tk.LEFT, padx=10)
        
        tk.Button(button_frame, text="Сброс", command=self.reset_timer,
                 font=('Arial', 14), bg='#95a5a6', fg='white', width=10).pack(side=tk.LEFT, padx=10)
        
        self.total_seconds = 25 * 60
        self.update_display()
        
    def setup_stopwatch(self):
        main_frame = tk.Frame(self.parent, bg='white')
        main_frame.pack(expand=True, fill=tk.BOTH, padx=50, pady=50)
        
        tk.Label(main_frame, text="⏱️ Секундомер", 
                font=('Arial', 20, 'bold'), bg='white').pack(pady=20)
        
        self.time_label = tk.Label(main_frame, text="00:00:00", 
                                  font=('Arial', 48, 'bold'), bg='white', fg='#2980b9')
        self.time_label.pack(pady=30)
        
        # Кнопки управления
        button_frame = tk.Frame(main_frame, bg='white')
        button_frame.pack(pady=30)
        
        self.start_btn = tk.Button(button_frame, text="Старт", command=self.start_stopwatch,
                                  font=('Arial', 14), bg='#27ae60', fg='white', width=10)
        self.start_btn.pack(side=tk.LEFT, padx=10)
        
        tk.Button(button_frame, text="Стоп", command=self.stop_timer,
                 font=('Arial', 14), bg='#e74c3c', fg='white', width=10).pack(side=tk.LEFT, padx=10)
        
        tk.Button(button_frame, text="Сброс", command=self.reset_timer,
                 font=('Arial', 14), bg='#95a5a6', fg='white', width=10).pack(side=tk.LEFT, padx=10)
        
        self.elapsed_time = 0
        
    def set_time(self, minutes):
        self.total_seconds = minutes * 60
        self.update_display()
        
    def start_timer(self):
        if not self.is_running:
            self.is_running = True
            self.start_btn.config(text="Пауза", bg='#f39c12')
            self.run_timer()
            
    def start_stopwatch(self):
        if not self.is_running:
            self.is_running = True
            self.start_time = datetime.now() - timedelta(seconds=self.elapsed_time)
            self.start_btn.config(text="Пауза", bg='#f39c12')
            self.run_stopwatch()
            
    def run_timer(self):
        if self.is_running and self.total_seconds > 0:
            minutes = self.total_seconds // 60
            seconds = self.total_seconds % 60
            self.time_label.config(text=f"{minutes:02d}:{seconds:02d}")
            self.total_seconds -= 1
            self.parent.after(1000, self.run_timer)
        elif self.total_seconds == 0:
            self.time_label.config(text="Время вышло!", fg='#e74c3c')
            self.is_running = False
            self.start_btn.config(text="Старт", bg='#27ae60')
            
    def run_stopwatch(self):
        if self.is_running:
            now = datetime.now()
            self.elapsed_time = int((now - self.start_time).total_seconds())
            
            hours = self.elapsed_time // 3600
            minutes = (self.elapsed_time % 3600) // 60
            seconds = self.elapsed_time % 60
            
            self.time_label.config(text=f"{hours:02d}:{minutes:02d}:{seconds:02d}")
            self.parent.after(1000, self.run_stopwatch)
            
    def stop_timer(self):
        self.is_running = False
        self.start_btn.config(text="Старт", bg='#27ae60')
        
    def reset_timer(self):
        self.is_running = False
        self.elapsed_time = 0
        if self.mode == "pomodoro":
            self.total_seconds = 25 * 60
            self.update_display()
        else:
            self.time_label.config(text="00:00:00")
        self.start_btn.config(text="Старт", bg='#27ae60')
        
    def update_display(self):
        minutes = self.total_seconds // 60
        seconds = self.total_seconds % 60
        self.time_label.config(text=f"{minutes:02d}:{seconds:02d}")