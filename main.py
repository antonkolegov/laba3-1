import tkinter as tk
from tkinter import ttk, messagebox



# 1. ЛОГИКА КОНВЕРТАЦИИ# 

class LengthConverter:
    """Конвертер для единиц длины."""
    UNITS = {
        'м': 1.0,
        'км': 1000.0,
        'см': 0.01,
        'мм': 0.001,
        'дюйм': 0.0254,
        'фут': 0.3048,
        'миля': 1609.34
    }

    @staticmethod
    def convert(value: float, from_unit: str, to_unit: str) -> float:
        if from_unit not in LengthConverter.UNITS:
            raise ValueError(f"Единица '{from_unit}' не поддерживается.")
        if to_unit not in LengthConverter.UNITS:
            raise ValueError(f"Единица '{to_unit}' не поддерживается.")
        meters = value * LengthConverter.UNITS[from_unit]
        return meters / LengthConverter.UNITS[to_unit]


class TemperatureConverter:
    """Конвертер для единиц температуры."""

    @staticmethod
    def convert(value: float, from_unit: str, to_unit: str) -> float:
        from_unit = from_unit.upper().strip()
        to_unit = to_unit.upper().strip()

        if from_unit == to_unit:
            return value

        # Промежуточное значение в градусах Цельсия
        celsius = value
        if from_unit == 'F':
            celsius = (value - 32) * 5 / 9
        elif from_unit == 'K':
            celsius = value - 273.15

        # Перевод в целевую единицу
        if to_unit == 'C':
            return celsius
        elif to_unit == 'F':
            return celsius * 9 / 5 + 32
        elif to_unit == 'K':
            return celsius + 273.15
        else:
            raise ValueError(f"Единица '{to_unit}' не поддерживается.")


class WeightConverter:
    """Конвертер для единиц массы."""
    UNITS = {
        'кг': 1.0,
        'г': 0.001,
        'мг': 0.000001,
        'т': 1000.0,
        'унция': 0.0283495,
        'фунт': 0.453592
    }

    @staticmethod
    def convert(value: float, from_unit: str, to_unit: str) -> float:
        if from_unit not in WeightConverter.UNITS:
            raise ValueError(f"Единица '{from_unit}' не поддерживается.")
        if to_unit not in WeightConverter.UNITS:
            raise ValueError(f"Единица '{to_unit}' не поддерживается.")
        kg = value * WeightConverter.UNITS[from_unit]
        return kg / WeightConverter.UNITS[to_unit]


# 2. ГРАФИЧЕСКИЙ ИНТЕРФЕЙС# 

class UnitConverterApp:
    """Основное окно приложения конвертера."""

    def __init__(self, root):
        self.root = root
        self.root.title("Конвертер физических величин")
        self.root.geometry("600x400")
        self.root.minsize(500, 300)

        # Словарь типов конвертации
        self.converter_map = {
            "Длина": LengthConverter,
            "Температура": TemperatureConverter,
            "Масса": WeightConverter
        }

        self.current_converter = LengthConverter

        # Переменные Tkinter
        self.value_var = tk.StringVar(value="0.0")
        self.from_unit_var = tk.StringVar()
        self.to_unit_var = tk.StringVar()
        self.result_var = tk.StringVar(value="Результат появится здесь")

        self.create_menu()
        self.create_widgets()

    def create_menu(self):
        """Создаёт меню приложения."""
        menubar = tk.Menu(self.root)
        self.root.config(menu=menubar)

        file_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Файл", menu=file_menu)
        file_menu.add_command(label="Выход", command=self.root.quit)

        settings_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Настройки", menu=settings_menu)
        settings_menu.add_command(label="Установить размер окна", command=self.open_size_dialog)

    def create_widgets(self):
        """Создаёт элементы управления."""
        main_frame = ttk.Frame(self.root, padding="20")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))

        # Тип конвертации
        ttk.Label(main_frame, text="Выберите тип:").grid(row=0, column=0, sticky=tk.W, pady=5)
        self.type_combo = ttk.Combobox(
            main_frame,
            values=list(self.converter_map.keys()),
            state="readonly"
        )
        self.type_combo.current(0)
        self.type_combo.grid(row=0, column=1, sticky=(tk.W, tk.E), pady=5)
        self.type_combo.bind("<<ComboboxSelected>>", self.on_type_changed)

        # Ввод значения
        ttk.Label(main_frame, text="Значение:").grid(row=1, column=0, sticky=tk.W, pady=5)
        ttk.Entry(main_frame, textvariable=self.value_var).grid(row=1, column=1, sticky=(tk.W, tk.E), pady=5)

        # Исходная единица
        ttk.Label(main_frame, text="Из:").grid(row=2, column=0, sticky=tk.W, pady=5)
        self.from_combo = ttk.Combobox(main_frame, textvariable=self.from_unit_var, state="readonly")
        self.from_combo.grid(row=2, column=1, sticky=(tk.W, tk.E), pady=5)

        # Целевая единица
        ttk.Label(main_frame, text="В:").grid(row=3, column=0, sticky=tk.W, pady=5)
        self.to_combo = ttk.Combobox(main_frame, textvariable=self.to_unit_var, state="readonly")
        self.to_combo.grid(row=3, column=1, sticky=(tk.W, tk.E), pady=5)

        # Кнопка
        ttk.Button(main_frame, text="Конвертировать", command=self.perform_conversion).grid(
            row=4, column=0, columnspan=2, pady=15
        )

        # Результат
        result_label = ttk.Label(main_frame, textvariable=self.result_var, font=("Arial", 11, "bold"), foreground="blue")
        result_label.grid(row=5, column=0, columnspan=2, pady=5)

        # Настройка растягивания
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        main_frame.columnconfigure(1, weight=1)

        # Инициализация единиц
        self.update_unit_lists()

    def on_type_changed(self, event=None):
        """Обновляет списки единиц при смене типа."""
        selected = self.type_combo.get()
        self.current_converter = self.converter_map[selected]
        self.update_unit_lists()

    def update_unit_lists(self):
        """Заполняет выпадающие списки единицами измерения."""
        if self.current_converter == LengthConverter:
            units = list(LengthConverter.UNITS.keys())
        elif self.current_converter == TemperatureConverter:
            units = ['C', 'F', 'K']
        elif self.current_converter == WeightConverter:
            units = list(WeightConverter.UNITS.keys())
        else:
            units = []

        self.from_combo['values'] = units
        self.to_combo['values'] = units
        if units:
            self.from_combo.set(units[0])
            self.to_combo.set(units[0])

    def perform_conversion(self):
        """Выполняет конвертацию и отображает результат."""
        try:
            value = float(self.value_var.get())
            from_unit = self.from_unit_var.get()
            to_unit = self.to_unit_var.get()

            if not from_unit or not to_unit:
                raise ValueError("Выберите единицы измерения.")

            result = self.current_converter.convert(value, from_unit, to_unit)
            self.result_var.set(f"{result:.6f} {to_unit}")

        except ValueError as e:
            messagebox.showerror("Ошибка ввода", str(e))
        except Exception as e:
            messagebox.showerror("Ошибка", f"Произошла ошибка: {e}")

    def open_size_dialog(self):
        """Открывает диалог для ввода нового размера окна."""
        dialog = tk.Toplevel(self.root)
        dialog.title("Размер окна")
        dialog.geometry("300x120")
        dialog.transient(self.root)
        dialog.grab_set()

        ttk.Label(dialog, text="Ширина (px):").grid(row=0, column=0, padx=10, pady=5, sticky=tk.W)
        width_var = tk.StringVar(value=str(self.root.winfo_width()))
        width_entry = ttk.Entry(dialog, textvariable=width_var)
        width_entry.grid(row=0, column=1, padx=10, pady=5)

        ttk.Label(dialog, text="Высота (px):").grid(row=1, column=0, padx=10, pady=5, sticky=tk.W)
        height_var = tk.StringVar(value=str(self.root.winfo_height()))
        height_entry = ttk.Entry(dialog, textvariable=height_var)
        height_entry.grid(row=1, column=1, padx=10, pady=5)

        def apply_size():
            try:
                w = int(width_var.get())
                h = int(height_var.get())
                if w < 400 or h < 300:
                    raise ValueError("Размер слишком мал (минимум: 400x300).")
                self.root.geometry(f"{w}x{h}")
                dialog.destroy()
            except ValueError as e:
                messagebox.showerror("Неверный размер", str(e))

        ttk.Button(dialog, text="Применить", command=apply_size).grid(row=2, column=0, columnspan=2, pady=10)


def main():
    """Запускает графическое приложение."""
    root = tk.Tk()
    app = UnitConverterApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()