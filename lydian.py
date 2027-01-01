from lexer import LEXER
from parser import PARSER
import sys

KEYWORDS = {"DATATYPES" : {"num":"INT_DATYPE",
                           "bool":"BOOL_DATYPE",
                           "txt":"STR_DATYPE"
                          }
           }
           
S_OPERATORS = {"+":"ADD_OP_TOR",
               "-":"SUB_OP_TOR",
               "*":"MUL_OP_TOR",
               "/":"DIV_OP_TOR",
               "=":"EQ_OP_TOR"
              }
              
A_OPERATORS = {"add":"ADD_OP_TOR",
               "sub":"SUB_OP_TOR",
               "mul":"MUL_OP_TOR",
               "div":"DIV_OP_TOR",
               "is":"EQ_OP_TOR",
               "plus":"ADD_OP_TOR",
               "minus":"SUB_OP_TOR",
               "multiply":"MUL_OP_TOR",
               "divide":"DIV_OP_TOR",
               "equals":"EQ_OP_TOR"
              }

SEPARATORS = {"(":"OPEN_PAREN_SE_TOR",
              ")":"CLOSE_PAREN_SE_TOR"
             }

LITERALS = {"BOOLEAN":{"true":"TRUE_LI_RAL",
                       "false":"FALSE_LI_RAL"
                      }
           }

class LYDIAN:
    def __init__(self):
        self.VERSION = "v0.1.0"
        self.KEYWORDS = KEYWORDS
        self.S_OPERATORS = S_OPERATORS
        self.A_OPERATORS = A_OPERATORS
        self.SEPARATORS = SEPARATORS
        self.LITERALS = LITERALS
        self.VARIABLE_TABLE = {}
        self.VALID_CH = 'abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ_+/*-= "()0123456789\n'
        self.LEXER = LEXER(self)
        self.PARSER = PARSER(self)
    
    def compile_file(self, filename):
        self.filename = filename
        self.LEXER.get_filename(filename)
        self.PARSER.get_filename(filename)
        fp = open(self.filename, "r")
        if fp is None:
            print("Compile Error: Unable to Open",self.filename)
            return
            
        line_num = 1
        for line in fp:
            tokens = self.LEXER.tokenize(line)
            print(f"TOKENS of Line {line_num}------> \n\n" ,tokens)
            print(f"\n\n")
            if not tokens:
                continue
            ast = self.PARSER.parse(tokens)
            print(f"AST TREE of Line {line_num}------>\n")
            ast.display()
            print(f"\n\n")
            line_num += 1

if __name__ == "__main__":
    if (len(sys.argv) < 2):
        print("Error: No Input Files Passed")
        print("Usage: lydian.py [file]")
        sys.exit(-1)
    
    lydian = LYDIAN()
    lydian.compile_file(sys.argv[1])
    