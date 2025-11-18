import tkinter as tk
from tkinter import ttk, messagebox
import json
import os
from datetime import datetime, timedelta
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.figure import Figure


class ExpenseTracker:
    def __init__(self, root):
        self.root = root
        self.root.title("💰 Expense Tracker")
        self.root.geometry("1200x800")
        self.root.configure(bg="#f0f0f0")

        # Данные
        self.transactions = []
        self.data_file = "transactions.json"

        # Категории
        self.expense_categories = [
            "Еда", "Транспорт", "Жильё", "Развлечения",
            "Покупки", "Здоровье", "Образование", "Связь",
            "Одежда", "Другое"
        ]

        self.income_categories = [
            "Зарплата", "Фриланс", "Подарок", "Инвестиции", "Другое"
        ]

        # Загрузка данных
        self.load_data()

        # Создание интерфейса
        self.create_widgets()

        # Обновление отображения
        self.update_display()

    def create_widgets(self):
        # Основной контейнер
        main_container = tk.Frame(self.root, bg="#f0f0f0")
        main_container.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        # Левая панель (ввод данных)
        left_panel = tk.Frame(main_container, bg="white", relief=tk.RAISED, bd=2)
        left_panel.pack(side=tk.LEFT, fill=tk.BOTH, padx=(0, 5), pady=0)
        left_panel.config(width=350)
        left_panel.pack_propagate(False)

        # Заголовок левой панели
        title_label = tk.Label(
            left_panel,
            text="💰 Новая транзакция",
            font=("Arial", 16, "bold"),
            bg="white",
            fg="#2C3E50"
        )
        title_label.pack(pady=15)

        # Баланс
        self.balance_frame = tk.Frame(left_panel, bg="#3498db", relief=tk.RAISED, bd=1)
        self.balance_frame.pack(fill=tk.X, padx=10, pady=10)

        tk.Label(
            self.balance_frame,
            text="Текущий баланс",
            font=("Arial", 11),
            bg="#3498db",
            fg="white"
        ).pack(pady=(10, 0))

        self.balance_label = tk.Label(
            self.balance_frame,
            text="0 ₽",
            font=("Arial", 24, "bold"),
            bg="#3498db",
            fg="white"
        )
        self.balance_label.pack(pady=(0, 10))

        # Тип транзакции
        type_frame = tk.Frame(left_panel, bg="white")
        type_frame.pack(fill=tk.X, padx=20, pady=10)

        tk.Label(
            type_frame,
            text="Тип:",
            font=("Arial", 10, "bold"),
            bg="white"
        ).pack(anchor=tk.W)

        self.transaction_type = tk.StringVar(value="expense")

        type_buttons_frame = tk.Frame(type_frame, bg="white")
        type_buttons_frame.pack(fill=tk.X, pady=5)

        tk.Radiobutton(
            type_buttons_frame,
            text="💸 Расход",
            variable=self.transaction_type,
            value="expense",
            font=("Arial", 10),
            bg="white",
            command=self.update_categories
        ).pack(side=tk.LEFT, padx=5)

        tk.Radiobutton(
            type_buttons_frame,
            text="💵 Доход",
            variable=self.transaction_type,
            value="income",
            font=("Arial", 10),
            bg="white",
            command=self.update_categories
        ).pack(side=tk.LEFT, padx=5)

        # Сумма
        amount_frame = tk.Frame(left_panel, bg="white")
        amount_frame.pack(fill=tk.X, padx=20, pady=10)

        tk.Label(
            amount_frame,
            text="Сумма:",
            font=("Arial", 10, "bold"),
            bg="white"
        ).pack(anchor=tk.W)

        self.amount_entry = tk.Entry(amount_frame, font=("Arial", 12), width=25)
        self.amount_entry.pack(fill=tk.X, pady=5)

        # Описание
        desc_frame = tk.Frame(left_panel, bg="white")
        desc_frame.pack(fill=tk.X, padx=20, pady=10)

        tk.Label(
            desc_frame,
            text="Описание:",
            font=("Arial", 10, "bold"),
            bg="white"
        ).pack(anchor=tk.W)

        self.description_entry = tk.Entry(desc_frame, font=("Arial", 12), width=25)
        self.description_entry.pack(fill=tk.X, pady=5)

        # Категория
        category_frame = tk.Frame(left_panel, bg="white")
        category_frame.pack(fill=tk.X, padx=20, pady=10)

        tk.Label(
            category_frame,
            text="Категория:",
            font=("Arial", 10, "bold"),
            bg="white"
        ).pack(anchor=tk.W)

        self.category_var = tk.StringVar()
        self.category_dropdown = ttk.Combobox(
            category_frame,
            textvariable=self.category_var,
            font=("Arial", 11),
            state="readonly",
            width=23
        )
        self.category_dropdown.pack(fill=tk.X, pady=5)
        self.update_categories()

        # Кнопка добавления
        add_button = tk.Button(
            left_panel,
            text="✓ Добавить транзакцию",
            font=("Arial", 12, "bold"),
            bg="#27ae60",
            fg="white",
            activebackground="#229954",
            activeforeground="white",
            cursor="hand2",
            relief=tk.FLAT,
            command=self.add_transaction
        )
        add_button.pack(fill=tk.X, padx=20, pady=20)

        # История транзакций
        history_label = tk.Label(
            left_panel,
            text="📋 История транзакций",
            font=("Arial", 12, "bold"),
            bg="white"
        )
        history_label.pack(pady=(20, 10))

        # Фрейм для списка и скроллбара
        list_frame = tk.Frame(left_panel, bg="white")
        list_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=(0, 10))

        scrollbar = tk.Scrollbar(list_frame)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        self.transactions_listbox = tk.Listbox(
            list_frame,
            font=("Courier", 9),
            yscrollcommand=scrollbar.set,
            selectmode=tk.SINGLE
        )
        self.transactions_listbox.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.config(command=self.transactions_listbox.yview)

        # Кнопка удаления
        delete_button = tk.Button(
            left_panel,
            text="🗑️ Удалить выбранную",
            font=("Arial", 10),
            bg="#e74c3c",
            fg="white",
            activebackground="#c0392b",
            activeforeground="white",
            cursor="hand2",
            relief=tk.FLAT,
            command=self.delete_transaction
        )
        delete_button.pack(fill=tk.X, padx=20, pady=(0, 10))

        # Правая панель (статистика и графики)
        right_panel = tk.Frame(main_container, bg="#f0f0f0")
        right_panel.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True, padx=(5, 0))

        # Фильтр периода
        filter_frame = tk.Frame(right_panel, bg="white", relief=tk.RAISED, bd=1)
        filter_frame.pack(fill=tk.X, pady=(0, 10))

        tk.Label(
            filter_frame,
            text="Период:",
            font=("Arial", 11, "bold"),
            bg="white"
        ).pack(side=tk.LEFT, padx=10)

        self.period_var = tk.StringVar(value="all")

        periods = [
            ("Неделя", "week"),
            ("Месяц", "month"),
            ("Год", "year"),
            ("Всё время", "all")
        ]

        for text, value in periods:
            tk.Radiobutton(
                filter_frame,
                text=text,
                variable=self.period_var,
                value=value,
                font=("Arial", 10),
                bg="white",
                command=self.update_display
            ).pack(side=tk.LEFT, padx=5)

        # Верхний фрейм для графиков
        charts_frame = tk.Frame(right_panel, bg="white", relief=tk.RAISED, bd=1)
        charts_frame.pack(fill=tk.BOTH, expand=True)

        # Создание фигуры matplotlib
        self.fig = Figure(figsize=(10, 8), facecolor='white')

        # Два графика
        self.ax1 = self.fig.add_subplot(211)  # Круговая диаграмма
        self.ax2 = self.fig.add_subplot(212)  # График баланса

        self.canvas = FigureCanvasTkAgg(self.fig, master=charts_frame)
        self.canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

    def update_categories(self):
        """Обновление списка категорий в зависимости от типа транзакции"""
        if self.transaction_type.get() == "expense":
            categories = self.expense_categories
        else:
            categories = self.income_categories

        self.category_dropdown['values'] = categories
        if categories:
            self.category_var.set(categories[0])

    def add_transaction(self):
        """Добавление новой транзакции"""
        try:
            amount = float(self.amount_entry.get())
            if amount <= 0:
                raise ValueError("Сумма должна быть больше нуля")
        except ValueError as e:
            messagebox.showerror("Ошибка", "Введите корректную сумму")
            return

        description = self.description_entry.get().strip()
        if not description:
            messagebox.showerror("Ошибка", "Введите описание транзакции")
            return

        category = self.category_var.get()
        if not category:
            messagebox.showerror("Ошибка", "Выберите категорию")
            return

        transaction = {
            "type": self.transaction_type.get(),
            "amount": amount,
            "description": description,
            "category": category,
            "date": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        }

        self.transactions.append(transaction)
        self.save_data()

        # Очистка полей
        self.amount_entry.delete(0, tk.END)
        self.description_entry.delete(0, tk.END)

        # Обновление отображения
        self.update_display()

        messagebox.showinfo("Успех", "Транзакция добавлена!")

    def delete_transaction(self):
        """Удаление выбранной транзакции"""
        selection = self.transactions_listbox.curselection()
        if not selection:
            messagebox.showwarning("Предупреждение", "Выберите транзакцию для удаления")
            return

        index = selection[0]

        # Получаем отфильтрованные транзакции
        filtered = self.get_filtered_transactions()

        if index < len(filtered):
            transaction = filtered[index]
            # Находим индекс в основном списке
            real_index = self.transactions.index(transaction)

            if messagebox.askyesno("Подтверждение", "Удалить эту транзакцию?"):
                self.transactions.pop(real_index)
                self.save_data()
                self.update_display()

    def get_filtered_transactions(self):
        """Получение отфильтрованных транзакций по периоду"""
        period = self.period_var.get()

        if period == "all":
            return self.transactions

        now = datetime.now()

        if period == "week":
            start_date = now - timedelta(days=7)
        elif period == "month":
            start_date = now - timedelta(days=30)
        elif period == "year":
            start_date = now - timedelta(days=365)
        else:
            return self.transactions

        filtered = []
        for t in self.transactions:
            trans_date = datetime.strptime(t["date"], "%Y-%m-%d %H:%M:%S")
            if trans_date >= start_date:
                filtered.append(t)

        return filtered

    def update_display(self):
        """Обновление всех элементов отображения"""
        self.update_balance()
        self.update_transactions_list()
        self.update_charts()

    def update_balance(self):
        """Обновление баланса"""
        balance = 0
        for t in self.transactions:
            if t["type"] == "income":
                balance += t["amount"]
            else:
                balance -= t["amount"]

        self.balance_label.config(text=f"{balance:,.2f} ₽")

        # Цвет в зависимости от баланса
        if balance >= 0:
            self.balance_frame.config(bg="#27ae60")
            self.balance_label.config(bg="#27ae60")
            for widget in self.balance_frame.winfo_children():
                if isinstance(widget, tk.Label):
                    widget.config(bg="#27ae60")
        else:
            self.balance_frame.config(bg="#e74c3c")
            self.balance_label.config(bg="#e74c3c")
            for widget in self.balance_frame.winfo_children():
                if isinstance(widget, tk.Label):
                    widget.config(bg="#e74c3c")

    def update_transactions_list(self):
        """Обновление списка транзакций"""
        self.transactions_listbox.delete(0, tk.END)

        filtered = self.get_filtered_transactions()

        # Сортировка по дате (новые сверху)
        filtered_sorted = sorted(filtered, key=lambda x: x["date"], reverse=True)

        for t in filtered_sorted:
            date_str = datetime.strptime(t["date"], "%Y-%m-%d %H:%M:%S").strftime("%d.%m %H:%M")
            symbol = "💸" if t["type"] == "expense" else "💵"
            sign = "-" if t["type"] == "expense" else "+"

            line = f"{date_str} {symbol} {t['description'][:15]:15} {sign}{t['amount']:>8.2f}₽"

            self.transactions_listbox.insert(tk.END, line)

            # Цвет строки
            index = self.transactions_listbox.size() - 1
            if t["type"] == "expense":
                self.transactions_listbox.itemconfig(index, fg="#e74c3c")
            else:
                self.transactions_listbox.itemconfig(index, fg="#27ae60")

    def update_charts(self):
        """Обновление графиков"""
        self.ax1.clear()
        self.ax2.clear()

        filtered = self.get_filtered_transactions()

        if not filtered:
            self.ax1.text(0.5, 0.5, 'Нет данных', ha='center', va='center', fontsize=14)
            self.ax2.text(0.5, 0.5, 'Нет данных', ha='center', va='center', fontsize=14)
            self.canvas.draw()
            return

        # График 1: Круговая диаграмма расходов по категориям
        expenses = [t for t in filtered if t["type"] == "expense"]

        if expenses:
            category_totals = {}
            for t in expenses:
                category = t["category"]
                if category in category_totals:
                    category_totals[category] += t["amount"]
                else:
                    category_totals[category] = t["amount"]

            categories = list(category_totals.keys())
            amounts = list(category_totals.values())

            colors = ['#e74c3c', '#3498db', '#2ecc71', '#f39c12', '#9b59b6',
                      '#1abc9c', '#34495e', '#e67e22', '#95a5a6', '#d35400']

            self.ax1.pie(amounts, labels=categories, autopct='%1.1f%%',
                         colors=colors[:len(categories)], startangle=90)
            self.ax1.set_title('Расходы по категориям', fontsize=12, fontweight='bold')
        else:
            self.ax1.text(0.5, 0.5, 'Нет расходов', ha='center', va='center', fontsize=12)
            self.ax1.set_title('Расходы по категориям', fontsize=12, fontweight='bold')

        # График 2: Динамика баланса
        sorted_transactions = sorted(filtered, key=lambda x: x["date"])

        dates = []
        balances = []
        current_balance = 0

        for t in sorted_transactions:
            if t["type"] == "income":
                current_balance += t["amount"]
            else:
                current_balance -= t["amount"]

            date_obj = datetime.strptime(t["date"], "%Y-%m-%d %H:%M:%S")
            dates.append(date_obj)
            balances.append(current_balance)

        if dates and balances:
            self.ax2.plot(dates, balances, marker='o', linestyle='-',
                          color='#3498db', linewidth=2, markersize=6)
            self.ax2.axhline(y=0, color='red', linestyle='--', linewidth=1, alpha=0.5)
            self.ax2.set_title('Динамика баланса', fontsize=12, fontweight='bold')
            self.ax2.set_xlabel('Дата')
            self.ax2.set_ylabel('Баланс (₽)')
            self.ax2.grid(True, alpha=0.3)

            # Форматирование дат на оси X
            self.fig.autofmt_xdate()

        self.fig.tight_layout()
        self.canvas.draw()

    def save_data(self):
        """Сохранение данных в JSON"""
        try:
            with open(self.data_file, 'w', encoding='utf-8') as f:
                json.dump(self.transactions, f, ensure_ascii=False, indent=2)
        except Exception as e:
            messagebox.showerror("Ошибка", f"Не удалось сохранить данные: {e}")

    def load_data(self):
        """Загрузка данных из JSON"""
        if os.path.exists(self.data_file):
            try:
                with open(self.data_file, 'r', encoding='utf-8') as f:
                    self.transactions = json.load(f)
            except Exception as e:
                messagebox.showerror("Ошибка", f"Не удалось загрузить данные: {e}")
                self.transactions = []


def main():
    root = tk.Tk()
    app = ExpenseTracker(root)
    root.mainloop()


if __name__ == "__main__":
    main()