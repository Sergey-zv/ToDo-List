class ThemeManager:
    """Менеджер тем оформления приложения."""

    def __init__(self):
        self.themes = {
            "light": {
                'bg': 'white', 'fg': 'black', 'accent': '#3498db',
                'sidebar_bg': '#34495e', 'sidebar_fg': 'white',
                'title_bg': '#2c3e50', 'title_fg': 'white'
            },
            "dark": {
                'bg': '#2c3e50', 'fg': 'white', 'accent': '#3498db',
                'sidebar_bg': '#34495e', 'sidebar_fg': 'white',
                'title_bg': '#1a252f', 'title_fg': 'white'
            },
            "blue": {
                'bg': '#ecf0f1', 'fg': '#2c3e50', 'accent': '#2980b9',
                'sidebar_bg': '#3498db', 'sidebar_fg': 'white',
                'title_bg': '#2980b9', 'title_fg': 'white'
            },
            "green": {
                'bg': '#ecf0f1', 'fg': '#2c3e50', 'accent': '#27ae60',
                'sidebar_bg': '#2ecc71', 'sidebar_fg': 'white',
                'title_bg': '#27ae60', 'title_fg': 'white'
            }
        }

    def apply_theme(self, theme_name, root, title_bar):
        """Применение темы ко всему приложению."""
        theme = self.themes.get(theme_name, self.themes["light"])
        self.apply_to_all_widgets(root, theme)

    def apply_to_all_widgets(self, widget, theme):
        """Рекурсивное применение темы ко всем виджетам."""
        try:
            if widget.winfo_class() in ('TFrame', 'Frame'):
                widget.config(bg=theme['bg'])
            elif widget.winfo_class() in ('TLabel', 'Label'):
                if 'title' in str(widget).lower():
                    widget.config(bg=theme['title_bg'], fg=theme['title_fg'])
                else:
                    widget.config(bg=theme['bg'], fg=theme['fg'])
            elif widget.winfo_class() in ('TButton', 'Button'):
                if 'close' in str(widget).lower():
                    widget.config(bg='#e74c3c', fg='white')
                else:
                    widget.config(bg=theme['accent'], fg='white')
        except Exception:
            pass

        # Рекурсивное применение к дочерним виджетам
        for child in widget.winfo_children():
            self.apply_to_all_widgets(child, theme)
