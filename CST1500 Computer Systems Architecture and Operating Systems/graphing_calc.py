import customtkinter as tk
from threading import Thread
import time

class CalculatorApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Calculator")
        self.resizable(False, False)
        self.calculator = Calculator(self)

class Calculator(tk.Frame):
    def __init__(self, parent):
        super().__init__(parent)
        self.pack(padx=10, pady=10)
        self.create_widgets()

    def create_widgets(self):
        # Display
        self.display = tk.Entry(self, width=30, font=('Arial', 14), bd=0, justify=tk.RIGHT)
        self.display.grid(row=0, column=0, columnspan=4, pady=10)

        # Buttons
        button_texts = [
            '7', '8', '9', '/',
            '4', '5', '6', '*',
            '1', '2', '3', '-',
            '0', '.', '=', '+'
        ]

        buttons = []
        row, col = 1, 0
        for text in button_texts:
            button = tk.Button(self, text=text, width=5, height=2, font=('Arial', 12), command=lambda t=text: self.button_click(t))
            button.grid(row=row, column=col, padx=5, pady=5)
            buttons.append(button)
            col += 1
            if col > 3:
                col = 0
                row += 1

        self.bind_buttons(buttons)

    def bind_buttons(self, buttons):
        for button in buttons:
            button.bind('<Enter>', lambda e: button.config(bg='lightgray'))
            button.bind('<Leave>', lambda e: button.config(bg='SystemButtonFace'))

    def button_click(self, text):
        if text == '=':
            Thread(target=self.calculate).start()
        elif text == 'C':
            self.display.delete(0, tk.END)
        else:
            self.display.insert(tk.END, text)

    def calculate(self):
        expression = self.display.get()
        try:
            result = eval(expression)
            self.display.delete(0, tk.END)
            self.display.insert(tk.END, str(result))
        except:
            self.display.delete(0, tk.END)
            self.display.insert(tk.END, 'Error')

app = CalculatorApp()
app.mainloop()
