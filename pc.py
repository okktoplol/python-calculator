#!/usr/bin/env python3

# pc - python calculator
# supports parsing files

import tkinter as tk
from tkinter import ttk
from tkinter import scrolledtext
from tkinter import filedialog as fd

class PythonCalculator:
    def __init__(self):
        self.root = tk.Tk()
        self.output_text_buffer = ""
        self.create_window()

    def create_window(self):
        self.root.grid_rowconfigure(0, weight=1)
        self.root.grid_columnconfigure(0, weight=1)
        
        frm = ttk.Frame(self.root, padding=10)
        frm.grid()
        
        ttk.Label(frm, text="python calculator").grid(column=1, row=0)
        ttk.Label(frm, text="enter expression: ").grid(column=0, row=2)
        
        expression: tk.Entry = ttk.Entry(frm, width=25)
        expression.grid(column=1, row=2, columnspan=2)
        
        ttk.Button(frm, text="import file", command=lambda: self.parse_file()).grid(column=0, row=3)
        ttk.Button(frm, text="solve", command=lambda: self.calculate(expression.get())).grid(column=1, row=3)
        ttk.Button(frm, text="export file", command=lambda: self.write_output_to_file()).grid(column=2, row=3)

        # used scrolledtext to allow scrolling, which is unsupported by normal entries and labels
        self.output_text = scrolledtext.ScrolledText(frm, background="white", height=5, width=40)
        self.output_text.grid(column=0, columnspan=3, row=4, rowspan=2)
        
        self.root.mainloop()

    # calculates the expression and sets output text to the result
    def calculate(self, expression: str):
        result = self.parse_expression(expression)
        self.output_text.insert("1.0", expression + " = " + str(result) + "\n")

    # both methods pick files with tkinter's filedialog, which should be system independent
    def write_output_to_file(self):
        filename = fd.asksaveasfilename()
        with open(filename, "a+") as contents:
            contents.writelines(self.output_text.get("1.0", "end"))

    def parse_file(self):
        filename = fd.askopenfilename()
        with open(filename, "r") as contents:
            for line in contents:
                self.calculate(line.strip()) # separate by \n
    # ---

    # parses a single expression
    def parse_expression(self, expression: str) -> float:
        # removes spaces to facilitate parsing
        expression = expression.replace(" ", "")

        stack = [[]] # stack[0] is the outermost (no parenthesis)

        token_builder = ""

        expect_value = True # true when next token is number

        for char in expression:
            if char.isdigit() or char == ".":
                token_builder += char
                
            elif char in "*/+-^":
                # means its - or + from the number itself (like in 2*-3)
                if expect_value and char in "+-":
                    token_builder += char
                else:
                    if token_builder != "":
                        stack[-1].append(float(token_builder))
                        token_builder = ""
                    
                    stack[-1].append(char)
                    expect_value = True
                
            elif char in "([{":
                if token_builder != "":
                    stack[-1].append(float(token_builder))
                    token_builder = ""
                    
                stack.append([]) # new parenthesis

                expect_value = True

            elif char in ")]}":
                if token_builder:
                    stack[-1].append(float(token_builder))
                    token_builder = ""
                    
                if len(stack) == 1:
                        raise ValueError(f"unbalanced closing: missing '('")

                inner = stack.pop() # ascend

                solved = self.solve(inner)

                stack[-1].append(solved)

                expect_value = False

            elif char == "#":
                if token_builder:
                    stack[-1].append(float(token_builder))
                    token_builder = ""
                break
            
            else:
                raise ValueError(f"unexpected character: '{char}'")

            # cant have 2 values in a row
            if char.isdigit() or char == ".":
                expect_value = False


        # flush last number
        if token_builder != "":
            stack[-1].append(float(token_builder))

        if len(stack) != 1:
            raise ValueError("unbalanced opening: missing ')'")

        return self.solve(stack[0])

    def solve(self, tokens: list) -> float:
        # tokens looks like [1.0, '+', 2.0, '*', 3.0]
        if len(tokens) == 0:
            raise ValueError("empty expression")
        if len(tokens) == 1:
            return tokens[0]

        # makes a clone (tokens = tokens would make a reference)
        tokens = tokens[:]
        
        # solve '^'
        i = 0
        while i < len(tokens):
            if tokens[i] == "^":
                base = tokens[i - 1]
                exp = tokens[i + 1]
                tokens[i - 1:i + 2] = [base ** exp] # tokens[i - 1:i + 2] substitutes tokens[i-1], tokens[i] and tokens[i+1] with [base ** exp]
                i += 2
            else:
                i += 1

        # * and /
        i = 1
        while i < len(tokens):
            if tokens[i] in "*/":
                a = tokens[i-1]
                op = tokens[i]
                b = tokens[i + 1]
                tokens[i - 1:i + 2] = [a * b if op == "*" else a / b]
            else:
                i += 2  

        # 3) handle '+' and '-' left-to-right
        i = 1
        while i < len(tokens):
            if tokens[i] in "+-":
                a = tokens[i-1]
                op = tokens[i]
                b = tokens[i + 1]
                tokens[i - 1:i + 2] = [a + b if op == "+" else a - b]
            else:
                i += 2

        if len(tokens) != 1:
            raise ValueError(f"malformed expression: {tokens}")
        return tokens[0]
        

if __name__ == "__main__":
    p = PythonCalculator()
