import sys

class LEXER:
    def __init__(self, lydian):
        self.lydian = lydian
        self.fp = None
        self.KEYWORDS = self.lydian.KEYWORDS
        self.S_OPERATORS = self.lydian.S_OPERATORS
        self.A_OPERATORS = self.lydian.A_OPERATORS
        self.SEPARATORS = self.lydian.SEPARATORS
        self.VALID_CH = self.lydian.VALID_CH
        self.LITERALS = self.lydian.LITERALS
        self.VARIABLE_TABLE = self.lydian.VARIABLE_TABLE
    
    def type_token(self,token,col,row, pre_tok):
        if token in self.S_OPERATORS:
            return self.S_OPERATORS[token]
        elif token in self.A_OPERATORS:
            return self.A_OPERATORS[token]
        elif token[0] == '"' and token[len(token) - 1] == '"':
            return "STRING_LI_RAL"   # STRING
        elif token in self.SEPARATORS:
            return self.SEPARATORS[token]
        elif token in self.LITERALS["BOOLEAN"]:
            return self.LITERALS["BOOLEAN"][token]
        elif token.lstrip("-").isdigit() or token.lstrip("+").isdigit():
            return "INT_32_LI_RAL"   # INTEGER
        elif token in self.KEYWORDS["DATATYPES"]:
            return self.KEYWORDS["DATATYPES"][token]
        else:
            if token[0].isdigit():
                print(f"{self.filename}:{col}:{row}    error : txt literal with preceeding digit is invalid")
                print(f"{" " * (len(self.filename) - 1 )}{col} |    {token}")
                sys.exit(-1)
            elif pre_tok and pre_tok[0][-6:] == "DATYPE":
                if token in self.VARIABLE_TABLE:
                    print(f"{self.filename}:{col}:{row} error: double declaration of variable")
                    print(f"{" " * (len(self.filename) - 1 )}{col} |    {token}")
                    sys.exit(-1)

                self.VARIABLE_TABLE[token] = pre_tok[0]
                return "BD_IDEN_F"  # Being Declared Identifier

            elif token in self.VARIABLE_TABLE:
                return "AD_IDEN_F"  # Already Declared Identifier

            else:
                return "AD_IDEN_F"  # Already Declared Identifier
    
    def split_tokens(self, filename, line, line_num):
        tokens = []
        st_idx = 0
        end_idx = 0
        in_string = False
        in_paren = 0
        
        for i in line:
            pre_tok = None
            if len(tokens) == 0:
                pre_tok = None
            else:
                pre_tok = tokens[len(tokens) - 1]
            
            if i not in self.VALID_CH:
                print(f"{self.filename}:{line_num}:{end_idx+1}    error : invalid character")
                print(f"{" " * (len(self.filename) - 1 )}{line_num} |    {i}")
                sys.exit(-1)
                
            elif in_string and i != '"':
                end_idx += 1
            
            elif i == "#":
                break
                
            elif i == " ":                    
                if st_idx != end_idx:
                    tokens.append((self.type_token(line[st_idx:end_idx],line_num,st_idx,pre_tok),line[st_idx:end_idx]))
                end_idx += 1
                st_idx = end_idx
            
            elif i == '"':
                if in_string:
                    string = line[st_idx-1:end_idx+1]
                    tokens.append((self.type_token(string,line_num,st_idx,pre_tok),string))
                    in_string = False
                else:
                    if st_idx != end_idx:
                        tokens.append((self.type_token(line[st_idx:end_idx],line_num,st_idx,pre_tok),line[st_idx:end_idx]))
                    in_string = True
                        
                end_idx += 1
                st_idx = end_idx
            
            elif i in self.SEPARATORS:
                if st_idx != end_idx:
                    tokens.append((self.type_token(line[st_idx:end_idx],line_num,st_idx,pre_tok),line[st_idx:end_idx]))
                tokens.append((self.type_token(i,line_num,st_idx,pre_tok),i))
                end_idx += 1
                st_idx = end_idx
                
            elif i in self.S_OPERATORS:
                if i == "-" or i == "+" and len(tokens) > 0 and tokens[len(tokens) - 1][0][-2:] == "OP":
                    end_idx += 1
                    continue
                    
                elif i == "-" or i == "+" and len(tokens) > 0 and tokens[len(tokens) - 1][0][-2:] == "SP":
                    end_idx += 1
                    continue
                    
                if st_idx != end_idx:
                    tokens.append((self.type_token(line[st_idx:end_idx],line_num,st_idx,pre_tok),line[st_idx:end_idx]))
                tokens.append((self.type_token(i,line_num,st_idx,pre_tok),i))
                end_idx += 1
                st_idx = end_idx
            
            elif i == "\n":
                continue
            
            else:
                end_idx += 1
        
        if in_string:
            print(f"{self.filename}:{line_num}:{st_idx-1}    error : unterminated txt literal")
            print(f"{" " * (len(self.filename) - 1 )}{line_num} |    {line[st_idx-1:end_idx]}")
            sys.exit(-1)
            
        if st_idx != end_idx:
            tokens.append((self.type_token(line[st_idx:end_idx],line_num,st_idx,pre_tok),line[st_idx:end_idx]))
            
        if len(tokens) == 0:
            return None
        return tokens
    
    def is_num(self, i):
        try:
            int(i)
            return True
        except ValueError:
            return False
    
    def tokenize(self, line, filename, line_num):
        self.filename = filename
        tokens = self.split_tokens(filename, line, line_num)
        
        if not tokens:
            return None
            
        return tokens