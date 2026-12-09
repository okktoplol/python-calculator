#!/usr/bin/env python3

# pc - python calculator
# supports parsing files

# TODO: gui, file parsing

class PythonCalculator:
    def __init__(self):
        pass

    # file: path to a file
    def parse_file(self, file: str):
        pass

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
                    
                new_list = []
                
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
        # tokens looks like [1, '+', 2, '*', 3]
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

    print(p.parse_expression("2*-3"))
    
