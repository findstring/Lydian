import sys

class Node:
    def __init__(self, name, value=None):
        self.name = name
        self.value = value
        self.child = []

    def add_child(self, child):
        self.child.append(child)
    
    def display(self, level=0):
        text = self.name

        if self.value is not None:
            text += f": {self.value}"

        print("  " * level + "|--" + text)

        for child in self.child:
            child.display(level + 1)

class PARSER:
    def __init__(self, lydian):
        self.lydian = lydian
        self.KEYWORDS = self.lydian.KEYWORDS
        self.S_OPERATORS = self.lydian.S_OPERATORS
        self.A_OPERATORS = self.lydian.A_OPERATORS
        self.SEPARATORS = self.lydian.SEPARATORS
        self.VALID_CH = self.lydian.VALID_CH
        self.LITERALS = self.lydian.LITERALS
        self.VARIABLE_TABLE = self.lydian.VARIABLE_TABLE
        self.line_num = 0
    
    def get_filename(self, filename):
        self.filename = filename
        
    def parse_declaration(self, tokens, i):
        declaration = Node("VariableDeclaration")

        declaration.add_child(
            Node("DataType", tokens[i][1])
        )
        
        if i == len(tokens) - 1:
            print(f"{self.filename}:{self.line_num}:- syntax error: expected identifier after - {tokens[i][1]}")
            sys.exit(-1)
        elif tokens[i + 1][0] != "BD_IDEN_F":
            print(f"{self.filename}:{self.line_num}:- syntax error: expected identifier after - {tokens[i][1]}")
            sys.exit(-1)
            
        i += 1
        
        declaration.add_child(
            Node("Identifier", tokens[i][1])
        )
        
        i += 2

        if i >= len(tokens):
            print(f"{self.filename}:{self.line_num}: syntax error: expected value")
            sys.exit(-1)
        
        expression, i = self.parse_expression(tokens, i)

        declaration.add_child(expression)

        return declaration, i + 1
    
    def parse_assignment(self, tokens, i):
        assignment = Node("Assignment")

        assignment.add_child(
            Node("Identifier", tokens[i][1])
        )

        i += 1

        if i >= len(tokens) or tokens[i][0] != "EQ_OP_TOR":
            print(f"{self.filename}:{self.line_num}:- syntax error: expected assignment operator")
            sys.exit(-1)

        i += 1

        if i >= len(tokens):
            print(f"{self.filename}:{self.line_num}: syntax error: expected value")
            sys.exit(-1)
        
        expression, i = self.parse_expression(tokens, i)

        assignment.add_child(expression)

        return assignment, i
        
    def power(self, op):
        if op == "EQ_OP_TOR":
            return 1

        elif op in ("ADD_OP_TOR", "SUB_OP_TOR"):
            return 3

        elif op in ("MUL_OP_TOR", "DIV_OP_TOR"):
            return 5

        return -1
    
    def parse_expression_with_left(self, tokens, i, left):
        op = tokens[i][0]
        op_pow = self.power(op)
        left_nd = Node("Left")
        left_nd.add_child(left)
        if i == len(tokens) - 1 or tokens[i+1][0][-6:] not in ("LI_RAL", "IDEN_F"):
            print(f"{self.filename}:{self.line_num}: syntax error: expected literal after {tokens[i][1]}")
            sys.exit(-1)
        right_nd = Node("Right")
        if i <= len(tokens) - 2:
            if i + 2 != len(tokens) and self.power(tokens[i + 2][0]) <= op_pow:
                exp = Node("BinaryExpression")
                nd = Node("Value")
                nd.add_child(Node(tokens[i+1][0],tokens[i+1][1]))
                right_nd.add_child(nd)
                exp.add_child(Node("Operator",tokens[i][1]))
                exp.add_child(left_nd)
                exp.add_child(right_nd)
                return self.parse_expression_with_left(tokens, i+2 ,exp)
            
            elif i + 2 != len(tokens) and self.power(tokens[i + 2][0]) > op_pow:
                op_index = i
                
                right, next_i = self.parse_expression(tokens, i + 2)
                right_nd.add_child(right)

                exp = Node("BinaryExpression")
                exp.add_child(Node("Operator", tokens[op_index][1]))
                exp.add_child(left_nd)
                exp.add_child(right_nd)
                if next_i < len(tokens):
                    return self.parse_expression_with_left(tokens, next_i, exp)
                return exp, next_i
                
            else:
                exp = Node("BinaryExpression")
                nd = Node("Value")
                nd.add_child(Node(tokens[i+1][0],tokens[i+1][1]))
                right_nd.add_child(nd)
                exp.add_child(Node("Operator",tokens[i][1]))
                exp.add_child(left_nd)
                exp.add_child(right_nd)
                return exp, i + 2
                
    
    def parse_expression(self, tokens, i):
        token = tokens[i]
        
        if token[0][-6:] in ("LI_RAL", "IDEN_F"):
            if i == len(tokens) - 1:
                nd = Node("Value")
                nd.add_child(Node(token[0],token[1]))
                return nd, i + 1
            elif tokens[i+1][0][-6:] == "OP_TOR":
                return self.parse_expression(tokens, i + 1)
            else:
                print(f"{self.filename}:{self.line_num}: syntax error: expected operator after {token[1]}")
                sys.exit(-1)
                
        elif token[0][-6:] == "OP_TOR":
            if i == 0 or tokens[i-1][0][-6:] not in ("LI_RAL", "IDEN_F"):
                print(f"{self.filename}:{self.line_num}: syntax error: expected literal before {token[1]}")
                sys.exit(-1)
                
            elif i == len(tokens) - 1 or tokens[i+1][0][-6:] not in ("LI_RAL", "IDEN_F"):
                print(f"{self.filename}:{self.line_num}: syntax error: expected literal after {token[1]}")
                sys.exit(-1)
            
            left_nd = Node("Left")
            
            left_op_pow = -1
            
            if i >= 2:
                left_op_pow = self.power(tokens[i - 2][0])

                if left_op_pow > self.power(token[0]):
                    lft, _ = self.parse_expression(tokens, i - 2)
                    left_nd.add_child(lft)
                else:
                    nd = Node("Value")
                    nd.add_child(Node(tokens[i-1][0], tokens[i-1][1]))
                    left_nd.add_child(nd)
            else:
                nd = Node("Value")
                nd.add_child(Node(tokens[i-1][0], tokens[i-1][1]))
                left_nd.add_child(nd)
                    
            right_nd = Node("Right")
            if i <= len(tokens) - 2:
                if i + 2 != len(tokens) and self.power(tokens[i + 2][0]) > self.power(token[0]):   
                    right, i = self.parse_expression(tokens, i + 2)
                    right_nd.add_child(right)
                    
                elif i + 2 != len(tokens) and self.power(tokens[i + 2][0]) <= self.power(token[0]) and (self.power(tokens[i+2][0]) == left_op_pow):
                    exp = Node("BinaryExpression")
                    nd = Node("Value")
                    nd.add_child(Node(tokens[i+1][0],tokens[i+1][1]))
                    right_nd.add_child(nd)
                    exp.add_child(Node("Operator",token[1]))
                    exp.add_child(left_nd)
                    exp.add_child(right_nd)
                    return exp, i + 2
                    
                elif i + 2 != len(tokens) and self.power(tokens[i + 2][0]) <= self.power(token[0]):
                    exp = Node("BinaryExpression")
                    nd = Node("Value")
                    nd.add_child(Node(tokens[i+1][0],tokens[i+1][1]))
                    right_nd.add_child(nd)
                    exp.add_child(Node("Operator",token[1]))
                    exp.add_child(left_nd)
                    exp.add_child(right_nd)
                    return self.parse_expression_with_left(tokens, i+2 ,exp)
                    
                elif i + 2 != len(tokens) and self.power(tokens[i + 2][0]) <= self.power(token[0]):
                    exp = Node("BinaryExpression")
                    nd = Node("Value")
                    nd.add_child(Node(tokens[i+1][0],tokens[i+1][1]))
                    right_nd.add_child(nd)
                    exp.add_child(Node("Operator",token[1]))
                    exp.add_child(left_nd)
                    exp.add_child(right_nd)
                    return self.parse_expression_with_left(tokens, i+2 ,exp)
                    
                else:
                    exp = Node("BinaryExpression")
                    nd = Node("Value")
                    nd.add_child(Node(tokens[i+1][0],tokens[i+1][1]))
                    right_nd.add_child(nd)
                    exp.add_child(Node("Operator",tokens[i][1]))
                    exp.add_child(left_nd)
                    exp.add_child(right_nd)
                    return exp, i + 2
                    
            else:
                nd = Node("Value")
                nd.add_child(Node(tokens[i+1][0],tokens[i+1][1]))
                right_nd.add_child(nd)
                i += 2
            
            exp = Node("BinaryExpression")
            exp.add_child(Node("Operator",token[1]))
            exp.add_child(left_nd)
            exp.add_child(right_nd)
            
            if i < len(tokens):
                return self.parse_expression_with_left(tokens, i, exp)
        
        return exp, i
            
    def parse(self, tokens):
        self.line_num += 1
        self.root = Node(f"Line {self.line_num}")
        
        def next(i):
            if i == len(tokens) - 1:
                return None
            return tokens[i + 1]
        
        def pre(i):
            if i == 0:
                return None
            return tokens[i - 1]
            
        i = 0

        while i < len(tokens):
            token = tokens[i]

            if token[0][-6:] == "DATYPE":
                if pre(i):
                    print(f"{self.filename}:{self.line_num}:- syntax error: invalid expression before datatype - {token[1]}")
                    sys.exit(-1)
                node, i = self.parse_declaration(tokens, i)
                self.root.add_child(node)
            
            elif token[0] == "AD_IDEN_F":
                if pre(i) and (pre(i)[0] == "CLOSE_PAREN_SE_TOR" or pre(i)[0][-6:] == "LI_RAL"):
                    print(f"{self.filename}:{self.line_num}:- syntax error: unexpected expression before - {token[1]}")
                    sys.exit(-1)
                    
                node, i = self.parse_assignment(tokens, i)
                self.root.add_child(node)
            
            else:
                node, i = self.parse_expression(tokens, i)
                self.root.add_child(node)
                i += 1
        
        return self.root