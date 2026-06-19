import regex
from sly import Lexer
from sly import Parser
import copy 
import re
import sys
import time
class DiamantLexer(Lexer):
    tokens = { NAME, NUMBER, STRING, IF, THEN, ELSE, FOR, FUN, TO, ARROW, EQEQ ,FSTRING,IN,FIND,CLASS,FILE,MEMBER,METHOD}
    ignore = '\t '
    literals = { '=', '+', '-', '/', '*', '(', ')', ',', ';' ,"{","}",":","[","]","$",">","<"}

    # Keywords and Operators
    IF = r'IF'
    THEN = r'THEN'
    ELSE = r'ELSE'
    FOR = r'FOR'
    FUN = r'FUN'
    TO = r'TO'
    FILE = r'file'
    ARROW = r'->'
    IN = r"IN"
    MEMBER = r"Member"
    METHOD = r"Method"
    CLASS = r"class"
    FIND = r"find"
    EQEQ = r'=='
    
    
    # Identifiers and Literals
    NAME = r'[a-zA-Z_][a-zA-Z0-9_]*'
    STRING = r'\".*?\"'
    
    @_(r'\$".*?"')
    def FSTRING(self, t):
        # Strip the $" and " 
        t.value = t.value[2:-1] 
        return t
   
    
    @_(r'\d+')
    def NUMBER(self, t):
        t.value = int(t.value)
        return t

    @_(r'#.*')
    def COMMENT(self, t):
        pass

    @_(r'\n+')
    def newline(self, t):
        self.lineno += t.value.count('\n')

class DiamantParser(Parser):
    tokens = DiamantLexer.tokens

    precedence = (
        
        ('left', '+', '-'),
        ('left', '*', '/'),
        ('left','['),
        ('right', 'UMINUS'),
        
    )

    

    def __init__(self):
        self.env = {}

    # @_('')
    # def statement(self, p):
    #     pass
    @_('stats')
    def program(self, p):
        return ("stats",p.stats)

    @_('')
    def statement(self,p):
        pass
        
    @_('stats statement ";"')
    def stats(self,p):
        return p.stats + [p.statement]

    @_('statement ";"')
    def stats(self,p):
        return [p[0]]
        
    @_("expr '[' expr ']'")
    def Index(self,p):
        return ("index",p.expr0,p.expr1)

    @_('Index')
    def expr(self,p):
        return p[0]

    @_('List')
    def expr(self,p):
        return p.List
        
    @_("'[' items ']'")
    def List(self,p):
        return ("List",p.items)
        
    @_("items ',' item")
    def items(self,p):
        return p.items + [p.item]
    
    @_("item")
    def items(self,p):
        return [p.item]
    @_('expr')
    def item(self,p):
        return p.expr

    # @_('STRING')
    # def item(self,p):
    #     return p.STRING

        
    @_('"{" keys "}"')
    def Dict(self,p):
        return p.keys

    @_('Dict')
    def expr(self,p):
        return ("Dict",p.Dict)
        
    @_('keys "," key')
    def keys(self,p):
        return p.keys + [p.key]

    @_('key')
    def keys(self,p):
        return [p.key]
    
    @_('expr ":" expr')
    def key(self,p):
        return [p.expr0,p.expr1] 

    @_("'{' statements '}'")
    def Block(self,p):
        return p.statements

    
        
    @_("statements ',' statement")
    def statements(self,p):
        return p.statements + [p.statement]

    
    @_("statement")
    def statements(self,p):
        return [p.statement]

    @_('NAME "{" expr "}" "=" ">" expr')
    def statement(self,p):
        return ("Reuse",p.NAME, p.expr0,p.expr1)


    @_('NAME "{" expr "}"')
    def expr(self,p):
        return ("Apply",p.NAME, p.expr)


    @_('"(" items ")"')
    def Tuple(self,p):
        return ("tuple",p.items)

    @_('Tuple')
    def expr(self,p):
        return p[0]
    #Automarker
    @_("FIND CLASS Tuple")
    def statement(self,p):
        if p[1]=="CLASS": pass
        return ("Find_mark",p.Tuple)

    @_("CLASS List  NAME  List Block expr")
    def statement(self,p):
        List = [p.List0,p.List1]
        return ("class",List,p.NAME,p.Block,p.expr)
        
    @_("MEMBER List  '<' NAME  '>' NAME  expr")
    def statement(self,p):
        
        return ("Member_declare",p.List,p.NAME0,p.NAME1,p.expr)


    @_('NAME NAME')
    def Parameter(self,p):
        return ("Paramater",p.NAME0,p.NAME1)

    @_('Parameter')
    def Parameters(self,p):
        return [p.Parameter]

    @_('Parameters "," Parameter')
    def Parameters(self,p):
        return p.Parameters + [p.Parameter]

    @_('"[" Parameters "]"')
    def Param_List(self,p):
        return ("Param_List",p[1])

        
    @_("METHOD List  '<' NAME  '>'  NAME  Param_List Block  expr")
    def statement(self,p):
        
        return ("Method_declare",p.List,p.NAME0,p.NAME1,p.Param_List,p.Block,p.expr)
    
    @_('NAME ":" expr')
    def statement(self,p):
        return ("Mark_attr", p.NAME,p.expr)
    #sections

    @_('list_comp')
    def expr(self,p):
        return p.list_comp
    @_("'[' expr FOR expr IN expr ']'")
    def list_comp(self,p):
        return ("List_comp",p.expr0,p.expr1,p.expr2)

    
    @_("'[' expr FOR expr IN expr IF condition ']'")
    def list_comp(self,p):
        return ("List_comp_if",p.expr0,p.expr1,p.expr2,p.condition)
    
   

    
            
    
    @_('FILE STRING Block')
    def statement(self,p):
        return ("File",p.STRING,p.Block)


    @_("'<' statement '>' ")
    def expr(self,p):
        return p[1]
    
    
    # @_('FOR var_assign TO expr THEN statement')
    # def statement(self, p):
    #     return ('for_loop', ('for_loop_setup', p.var_assign, p.expr), p.statement)
    @_('FOR statement TO expr THEN Block')
    def statement(self, p):
        r = ("var_assign",p.statement[1],p.statement[2])
        
        return ('for_loop', ('for_loop_setup', r, p.expr), p.Block)

    @_('FOR NAME IN expr THEN Block')
    def statement(self, p):
        
        return ('for_in_loop', p.NAME,p.expr, p.Block)

    

    @_('IF condition THEN Block ELSE Block')
    def statement(self, p):
        return ('if_stmt', p.condition, ('branch', p.Block0, p.Block1))

    @_('FUN NAME "("  ")" ARROW statement')
    def statement(self, p):
        return ('fun_def', p.NAME ,p.statement)



    @_('NAME "(" expr ")"')
    def expr(self,p):
        return ("Builtin_func",p.NAME,p.expr)
    @_('NAME "(" expr ")"')
    def statement(self,p):
        return ("Builtin_func",p.NAME,p.expr)

    # @_('NAME "(" expr ")"')
    # def statement(self,p):
    #         return ("Builtin_func",p.NAME,p.expr)
        
    @_('NAME "(" ")"')
    def statement(self, p):
        return ('fun_call', p.NAME)

    @_('expr EQEQ expr')
    def condition(self, p):
        return ('condition_eqeq', p.expr0, p.expr1)

    # @_('var_assign')
    # def statement(self, p):
    #     return p.var_assign

    @_('NAME "=" expr')
    def statement(self, p):
        return ('var_assign', p.NAME, p.expr)



    @_('NAME "+" "=" expr')
    @_('NAME "-" "=" expr')
    @_('NAME "*" "=" expr')
    @_('NAME "/" "=" expr')
    def statement(self, p):
        
        return ('var_assign_sign', p.NAME,p[1], p.expr)

   

    # @_('NAME "=" STRING')
    # def statement(self, p):
    #     return ('var_assign', p.NAME, p.STRING)

    # @_('expr')
    # def statement(self, p):
    #     return p.expr

    @_('expr "+" expr')
    def expr(self, p):
        return ('add', p.expr0, p.expr1)

    @_('expr "-" expr')
    def expr(self, p):
        return ('sub', p.expr0, p.expr1)

    @_('expr "*" expr')
    def expr(self, p):
        return ('mul', p.expr0, p.expr1)

    @_('expr "/" expr')
    def expr(self, p):
        return ('div', p.expr0, p.expr1)

    @_('"-" expr %prec UMINUS')
    def expr(self, p):
        return ('neg', p.expr)


    @_('STRING')
    def expr(self,p):
        return p.STRING
        
    @_('NAME')
    def expr(self, p):
        return ('var', p.NAME)

    @_('NUMBER')
    def expr(self, p):
        return ('num', p.NUMBER)


class Str:
    def __init__(self,val):
        self.val = val

    
class Types:
    Types = [Str]
    def __init(self):
        pass

class DiamantNode:
    def __init__(self, tag_type, text="", styles=None, children=None):
        self.tag_type = tag_type
        self.text = text.strip('"\'')
        self.styles = styles if styles else [] # Expects [[('var', 'k'), ('num', v)], ...]
        self.children = children if children else []

    def _generate_css(self):
        """Converts the list of pairs into a valid inline CSS string."""
        # Common shorthand mapping
        map_css = {'bg': 'background', 'sz': 'font-size', 'c': 'color', 'p': 'padding', 'm': 'margin'}
        
        rules = []
        for pair in self.styles:
            key = pair[0][1]
            val = pair[1]#[1]
            
            # Map shorthand to real CSS or use raw key
            prop = map_css.get(key, key)
            
            # Auto-add 'px' to integers, otherwise strip quotes
            value = f"{val}px" if isinstance(val, int) else str(val).strip('"\'')
            rules.append(f"{prop}:{value}")
            
        return ";".join(rules)

    def render(self,txt=""):
        """Compiles the node and all nested children into HTML."""
        style_attr = self._generate_css()
        style_str = f' style="{style_attr}"' if style_attr else ""
        
        # Recursively render children
        child_html = "".join([c.render() if hasattr(c, 'render') else str(c) for c in self.children])
        
        return f"<{self.tag_type}{style_str}>{self.text}{txt}{child_html}</{self.tag_type}>"



class DiamantExecutor:
    def __init__(self, tree, env):
        self.env = env
        self.Output = []
        self.ClassStack = []
        self.MethodStack = []
        self.FindStack =[]
        self.Contents = {"Files":[],"Current_File":"","Files_Content":{"Current_File":{}}}
        result = self.walkTree(tree)
        if result is not None:
            if isinstance(result, int) or (isinstance(result, str) and result.startswith('"')):
                print(result)

    def hydrate(self,fstr, env):
        content = fstr[2:-1]  # Strip $" and "
        keys_to_swap = []
        temp = ""
        inside = False
    
        # Single pass scan
        for char in content:
            if char == '{':
                inside = True
                temp = ""
            elif char == '}':
                inside = False
                keys_to_swap.append(temp)
            elif inside:
                temp += char
    
        # Final replacement loop
        for k in keys_to_swap:
            content = content.replace(f"{{{k}}}", str(env.get(k, f"{{{k}}}")))
        
        return content

    def clean_code(self,text):
        # Remove single line comments
        text = regex.sub(r"//.*", "", text)
        # Remove multi-line comments
        text = regex.sub(r"/\*[\s\S]*?\*/", "", text)
        return text


    # def find_class(self,txt,Tuple):
    #         pattern = r"""(?x)
    #                         ((?:\w+\s+)*)class\s+\b""" + Tuple[0] + r"""\b(?:\s*:[^{]+)?\s*
    #                         \{
    #                             (?P<body>
    #                                 (?:
    #                                     [^{}]
    #                                     |
    #                                     (?P<braces>\{ (?: [^{}] | (?&braces) )* \})
    #                                 )*
    #                             )
    #                         \}
    #                     """
    #                     
    #         match = regex.search(pattern, txt, regex.MULTILINE | regex.DOTALL)
    #         if match:
    #             modifiers = match.group(1).strip()
    #             name = match.group(2)
    #             body_txt = match.group("body").strip()
    #             return {"Name":name,"Mods":modifiers,"Body":body_txt}

    def find_class(self,txt,Tuple):
        pattern = r"""(?x)
            ((?:\w+\s+)*)class\s+\b""" + Tuple[0] + r"""\b
            (?:\s*:\s*(?P<inheritance>[^{]+))?  # <-- Added this group
            \s*\{
                (?P<body>
                    (?:
                        [^{}]
                        |
                        (?P<braces>\{ (?: [^{}] | (?&braces) )* \})
                    )*
                )
            \}
        """
        pattern = r"""(?x)
            # 1. Capture Modifiers (public, private, partial, etc.)
            (?P<mods>(?:\w+\s+)*)
            
            # 2. Match the Keyword and Class Name from your DSL Tuple
            class\s+\b""" + Tuple[0] + r"""\b
            
            # 3. Capture Inheritance (optional) - stops right before the opening {
            (?:\s*:\s*(?P<inheritance>[^{]+))?
            
            # 4. The Recursive Body Capture
            \s*\{
                (?P<body>
                    (?:
                        [^{}]       # Match non-brace characters
                        |
                        (?P<re_braces>\{ (?: [^{}] | (?&re_braces) )* \}) # Recurse for nested {}
                    )*
                )
            \}
        """
        
        match = regex.search(pattern, txt, regex.MULTILINE | regex.DOTALL)
        if match:
            modifiers = match.group(1).strip()
            # If no inheritance found, .group("inheritance") returns None
            inherits = match.group("inheritance").strip() if match.group("inheritance") else ""
            body_txt = match.group("body").strip()
            
            return {
                "Name": Tuple[0], 
                "Mods": modifiers, 
                "Inherits": inherits, # e.g., "ILinkedList, IDisposable"
                "Body": body_txt
            }

    def get_method_details(self,target_method, class_body):
        # target_method = "Add"
        #get_method_details("Add", body_txt)
        pattern = r"(?x) " \
                  r"((?:\w+\s+)*)" + target_method + r"\s*" \
                  r"\((?P<args>[^)]*)\)\s*" \
                  r"(?P<m_braces> \{ (?: [^{}] | (?&m_braces) )* \} )"
    
        match = regex.search(pattern, class_body, regex.DOTALL)
    
        if match:
            modifiers = match.group(1).strip()
            args = match.group("args").strip()
            # Extract content inside the braces
            full_block = match.group("m_braces")
            method_body = full_block[1:-1].strip()
            
            return {
                "mods": modifiers,
                "args": args,
                "body": method_body
            }
        return None

    def get_member_details(self, target_name, class_body):
        # pattern captures: [modifiers] <type> target_name [ {property_block} or ; ]
        pattern = r"(?x)" \
                  r"(?P<mods>(?:\w+\s+)*)" \
                  r"(?P<type>[\w<>\[\], ]+)\s+" \
                  r"\b" + (target_name if target_name != "*" else r"\w+") + r"\b\s*" \
                  r"(?P<tail>\{[^{}]*\}|;)"
    
        # Using regex.finditer if target_name is "*" to get all members
        matches = regex.finditer(pattern, class_body)
        results = []
    
        for match in matches:
            results.append({
                "mods": match.group("mods").strip(),
                "type": match.group("type").strip(),
                "is_property": "{" in match.group("tail"),
                "full_match": match.group(0)
            })
        
        return results if target_name == "*" else (results[0] if results else None)
    def probe_body_content(self,requirement, body):
        
          pattern = regex.escape(requirement)
          pattern = pattern.replace(r'\ ', r'\s+')
                                                                                                                                                                      
                                                                                                                                                                      
          for op in [r'\.', r'\=', r'\(', r'\)', r'\[', r'\]', r'\;', r'\<', r'\>']:
            pattern = pattern.replace(op, rf'\s*{op}\s*')
                                                                                                                                                                  
            match = regex.search(pattern, body, regex.VERSION1)
                                                                                                                                                                      
          return match.group(0) if match else None                                                                                                    
    def walkTree(self, node):
        if isinstance(node, int): return node
        if isinstance(node, str): return node[1:-1]
        if node is None: return None


        
        
        tag = node[0]
        if tag == "stats":
            for i in node[1]:
                self.walkTree(i)


        if tag=="Mark_attr":
            
            T_Marks=0
            M_Marks=0
            Type = node[1]
            expr = self.walkTree(node[2])
            body=""
            if len(self.MethodStack)>0:
                
                body = self.MethodStack[-1]["body"]

        
            if Type.lower()=="lines":
                  
                  if len(expr)>1:
                    return (expr[1]['exist'] if len(body.split("\n")) < expr[0] else 0 ,expr[1]['exist'])
                  return (expr[2]['exist'] if len(body.split("\n")) > expr[0] and len(body.split("\n")) < expr[1] else 0 ,expr[2]['exist'])
            if Type.lower()=="contains":
               
                con = self.probe_body_content(expr[0],body)
                return (expr[1]["exist"] if con else 0,expr[1]["exist"])

            return (0,0)
        if tag=="Paramater":
            return [node[1],node[2]]

        if tag == "Param_List":
            return [self.walkTree(i) for i in node[1]]

        if tag=="Method_declare":
            #("Method_declare",p.List,p.NAME0,p.NAME1,p.Param_List,p.Block,p.expr)
            T_Marks=0
            Attrs = node[1][1]
            Attrs = [i[1] for i in Attrs]
            Type = node[2]
            Name = node[3]
            body = self.get_method_details(Name,self.ClassStack[-1])
            self.MethodStack.append(body)
            Param_List = self.walkTree(node[4])
            
            Block = node[5]
            Total = [self.walkTree(i) for i in Block]
            T_Marks += sum([ i[0] for i in Total])
            M_Marks = sum([ i[1] for i in Total])
            Marks_Dict = self.walkTree(node[6])

            
            for key,val in Marks_Dict.items():
                if key=="exist":
                    T_Marks+=val if body else 0
                    M_Marks+=val

                if key=="signature_match":
                    Mods = body["mods"].split(" ")
                    
                    #T_Marks+= val  if sorted(Attrs) == sorted(Mods) else -100 sum([val/2 for i,j in enumerate(sorted(Mods) if len(Mods) < len(Attrs) else sorted(Attrs)) if Attrs[i] == Mods[i]])
                   
                    T_Marks += val if sorted(Attrs) == sorted(Mods)  else sum([[val / len (Mods) if len(Mods) > len(Attrs) else val/len(Attrs)  ][0] for i in list(set(Mods) & set(Attrs))])
                    M_Marks+=val
                if key=="args":                    
                    T_Marks+=val if sorted(sorted([i.split(" ") for i in body['args'].split(",") ])) == sorted(Param_List) else sum([[val / len(Param_List) if len(Param_List) > len(sorted([i.split(" ") for i in body['args'].split(",") ])) else val/len(sorted([i.split(" ") for i in body['args'].split(",") ]))][0] for i in Param_List])
                    M_Marks+=val 
                    #a=sum([[val / len(Param_List) if len(Param_List) > len(sorted([i.split(" ") for i in body['args'].split(",") ])) else val/len(sorted([i.split(" ") for i in body['args'].split(",") ]))][0] for i in Param_List]) if sum([[val / len(Param_List) if len(Param_List) > len(sorted([i.split(" ") for i in body['args'].split(",") ])) if val/len(sorted([i.split(" ") for i in body['args'].split(",") ]))][0] >=0 else sum([[-val / len(Param_List) if len(Param_List) > len(sorted([i.split(" ") for i in body['args'].split(",") ])) else -val/len(sorted([i.split(" ") for i in body['args'].split(",") ]))][0]
                                        
               
            self.MethodStack.pop()
            return T_Marks,M_Marks
            
        if tag=="Member_declare":
            T_Marks=0
            
            Attrs = node[1][1]
            Attrs = [i[1] for i in Attrs]
            
            #Attrs = [i[1] for i in Attrs]
            Type = node[2]
            Name = node[3]
            Dict_Marks = self.walkTree(node[4])
            member = self.get_member_details(Name,self.ClassStack[-1])
            if not member:
                
                return (0,sum([val for key,val in Dict_Marks.items()]))
            M_Marks = 0
            for key,val in Dict_Marks.items():
                if key=="exist":
                    T_Marks += val
                    M_Marks += val
                    
                elif key=="signature_match":
                    T_Marks += val if sorted(Attrs)==member["signature_match"] else 0
                    M_Marks += val
            return (T_Marks,M_Marks) 
            #{'mods': 'public', 'type': 'int', 'is_property': True, 'full_match': 'public int a {get; set;}'}
            
    
        if tag=="class":
            T_Marks = 0
            Marks_Dict = self.walkTree(node[4])
           
            Name = node[2]
            Mods = node[1][0][1]
            
            
            Inherit = node[1][1][1]
            Mods = [ i[1] for i in Mods]
           
            Inherit = [ i[1] for i in Inherit]

            
            if len(self.ClassStack)<1:
               
                Contents= self.find_class(self.Contents["Files_Content"]["Current_File"]["Contents"],(Name))
                #{'Name': 'D', 'Mods': 'public', 'Inherits': 'ILinkedList', 'Body': 'public int b {get;set;}\n            public void Add(int data) {\n                if(data > 0) {\n                    // Inner logic\n                }\n            }'}
                stack=None
                if len(self.FindStack) > 0:
                    
                    for i in self.FindStack:
                        
                        if Contents["Name"] == i[0]:
                            stack = i
                    
                    
                    if stack:
                        Mods = stack[1]
                        Inherit = stack[2]
                        Marks_Dict = stack[3]
                    
                    
                self.ClassStack.append(Contents["Body"])   
            else:
            
                Contents = self.ClassStack[-1]
                
                Contents = self.find_class(Contents,(Name))
                
                
            
            Total = [self.walkTree(i) for i in node[3]]
            
            if not Contents:
                #check global scop
                self.FindStack.append([Name,Mods,Inherit,Marks_Dict])
                return (0,sum([val for key,val in Marks_Dict.items()]))
            #fix
            try:
                T_Marks += sum([i[0] for i in Total])
            except:
                pass
            try:
                M_Marks = sum([i[1] for i in Total])
            except:
                M_Marks=0
            for key,val in Marks_Dict.items():
                if key=="exist":
                    C = Contents["Body"]
                    T_Marks += Marks_Dict[key] if Contents else 0
                    M_Marks += Marks_Dict[key]
                    
                elif key=="signature_match": 
                    C = Contents["Mods"].split(" ")
                   
                                 
                    T_Marks += val  if sorted(C) == sorted(Mods) else sum([[val /len(Mods) if len(Mods) >  len(C) else val/len(C)][0]for i in  list(set(Mods) & set(C))])
                    
                    M_Marks+=val
                elif key == "inherits":
                    C = [Contents["Inherits"]]
                                        
                    T_Marks += Marks_Dict[key]  if C == Inherit else 0
                    M_Marks+=Marks_Dict[key]
                
            self.ClassStack.pop()
            return (T_Marks,M_Marks)
            
        if tag=="File":
            file = self.walkTree(node[1])
            with open(self.walkTree(node[1]),"r") as f:
                #well see about checking for dups
                self.Contents["Files"].append(file)
                self.Contents["Current_File"] = file
                self.Contents["Files_Content"]["Current_File"] = {"Contents":f.read()}

            
            
            
           
            res = [self.walkTree(i) for i in node[2]]
            
            return res
                
            
        if tag=="Find_mark":
            file = "test.txt"
            #Class Name, 
            with open(file,"r") as f:
                txt = f.read()
            txt = self.clean_code(txt)
           
            Tuple = self.walkTree(node[1])

            
            # pattern = rf"""(?x)                       # Verbose mode for readability
            #     ((?:\w+\s+)*)class\s+(\w+)            # Modifiers and Name
            #     (?:\s*:[^{]+)?                        # Optional Inheritance
            #     \s*
            #     (?P<braces>                           # Start named group 'braces'
            #         \{                                # Match opening {
            #             (?:
            #                 [^{}]                     # Any char except { or }
            #                 |
            #                 (?&braces)                # RECURSE only the 'braces' group
            #             )*
            #         \}                                # Match closing }
            #     )
            # """
            # pattern = r"""(?x)
            #     ((?:\w+\s+)*)class\s+(\w+)(?:\s*:[^{]+)?\s*
            #     \{
            #         (?P<body>
            #             (?:
            #                 [^{}]
            #                 |
            #                 (?P<braces>\{ (?: [^{}] | (?&braces) )* \})
            #             )*
            #         )
            #     \}
            # """
           
            
            # pattern = r"""(?x)
            #     ((?:\w+\s+)*)class\s+ \b""" + Tuple[0] + r"""\b (?:\s*:[^{]+)?\s*
            #     \{{
            #         (?P<body>
            #             (?:
            #                 [^{{}}]
            #                 |
            #                 (?P<braces>\{{ (?: [^{{}}] | (?&braces) )* \}})
            #             )*
            #         )
            #     \}}
            # """
            pattern = r"""(?x)
                ((?:\w+\s+)*)class\s+\b""" + Tuple[0] + r"""\b(?:\s*:[^{]+)?\s*
                \{
                    (?P<body>
                        (?:
                            [^{}]
                            |
                            (?P<braces>\{ (?: [^{}] | (?&braces) )* \})
                        )*
                    )
                \}
            """
            
            match = regex.search(pattern, txt, regex.MULTILINE | regex.DOTALL)

            
            Class = self.find_class(txt,Tuple)
            #print(self.get_method_details("Add",Class["Body"]))
            if match:
                Class["mods"] = match.group(1).strip()
                Class["Name"] = match.group(2)
                Class["Body"] = match.group("body").strip()
                
                
            #print(self.walkTree(node[1]))
            
        if tag=="tuple":
            return tuple( self.walkTree(i) for i in node[1])
        if tag=="Apply":
            self.old = self.env
            self.env = copy.deepcopy(self.env)
            
           
            var = self.env[node[1]]
            new_args = self.walkTree(node[2])
            args = var["args"]
            pattern = var["pattern"]
            for i,j in zip(args,new_args):
                self.env[i] = j
            res = self.walkTree(pattern)

            self.env = self.old
            
            return res
        if tag == "Reuse":
            var = node[1]
            args = node[2]
            args = [i[1] for i in args[1]]
            
            pattern = node[3]
            self.env[var] = {"args": args, "pattern":pattern}
            return 
            

            
        if tag=="Builtin_func":
            expr = self.walkTree(node[2])
            if not isinstance(expr,list):
                
                expr = [expr]
                
            name = node[1]
            if name == "print":
                print(*expr)
                
                return "".join([str(i) for i in expr])
            if name == "input":
                return input(expr[0])
            if name == "type":
            
                return [type(i) for i in expr] if len(expr) > 1 else type(*expr)

            if name == "time":
                
                return time.time()
            else:
                return node[2]
            
        if tag=="var_assign_sign":
            var = node[1]
            expr = self.walkTree(node[3])
            if node[2] == "+":
                self.env[var]+=expr
            elif node[2]=="-":
                self.env[var]-=expr
            elif node[2]=="*":
                self.env[var]*=expr
            elif node[2]=="/":
                self.env[var]/=expr
            return ""
            
        if tag=='Dict':
            env={}
     
            for i in node[1]:
             
                env[i[0][1]] = self.walkTree(i[1])
            return env
            
        if tag == "List_comp_if":
            expr1=node[1]
            expr2=node[2][1]
            expr3=self.walkTree(node[3])
            condition = node[4]
            l=[]
                        
            for i in expr3:
                            
                self.env[expr2] = i
                if self.walkTree(condition):
                    l.append(self.walkTree(expr1))
            
            self.env.pop(expr2, None)
            return l
        if tag=="List_comp":
            expr1=node[1]
            expr2=node[2][1]
            expr3=self.walkTree(node[3])
            l=[]
            
            for i in expr3:
                
                self.env[expr2] = i
                l.append(self.walkTree(expr1))

            self.env.pop(expr2, None)
            return l


            
        if tag=="for_in_loop":
            var_name = node[1]
            old_env = copy.deepcopy(self.env)
            
            expr = self.walkTree(node[2])
            Block = node[3]
            res = ""
            for i in expr:
                self.env[var_name] = i
                for j in Block:
                    res += self.walkTree(j)
            

            
            self.env = old_env
            
            return res
            
        if tag=="index":
          
            expr1 = self.walkTree(node[1])
            expr2 = self.walkTree(node[2])
            
          
            return expr1[expr2]
        if tag=="List":
            
            l = []
            for i in node[1]:
                l.append(self.walkTree(i))
            return l

            
       
              

            
        if tag == 'num': return node[1]
        if tag == 'str': return node[1]
        
        if tag == 'add': 
            return self.walkTree(node[1]) + self.walkTree(node[2])
        if tag == 'sub': return self.walkTree(node[1]) - self.walkTree(node[2])
        if tag == 'mul': return self.walkTree(node[1]) * self.walkTree(node[2])
        if tag == 'div': return self.walkTree(node[1]) / self.walkTree(node[2])
        if tag == 'neg': return -self.walkTree(node[1])

        if tag == 'var_assign':
            
            self.env[node[1]] = self.walkTree(node[2])
            
            
            return node[1]

        if tag == 'var':
            try:
                return self.env[node[1]]
            except KeyError:
                print(f"💎 Error: Undefined variable '{node[1]}'")
                return 0

        if tag == 'if_stmt':
            cond = self.walkTree(node[1])
            block1= node[2][1]
            block2 = node[2][2]
            return [self.walkTree(i) for i in block1] if cond else [self.walkTree(i) for i in block2]

        if tag == 'condition_eqeq':
            return self.walkTree(node[1]) == self.walkTree(node[2])

        if tag == 'fun_def':
            self.env[node[1]] = node[2]
            return f"Function {node[1]} Defined"

        if tag == 'fun_call':
            func = self.env.get(node[1])
            if func:
                return self.walkTree(func)
            print(f"💎 Error: Undefined function '{node[1]}'")
            return 0

        if tag == 'for_loop':
            setup = node[1] # for_loop_setup
            res = []
            
            var_name, _  = self.walkTree(setup[1]), self.walkTree(setup[2]) # Needs refinement for direct access
            
           
            end_val = self.walkTree(setup[2])
            for i in range(0,end_val): 
                for j in node[2]:
                    
                    res.append(self.walkTree(j))
                self.env[var_name]+=1
            
            # Note: For loop logic in tree-walkers usually requires internal env updates
            # I kept your logic but cleaned the variable access
          
            return res
            return "Loop Executed"

if __name__ == '__main__':
    lexer = DiamantLexer()
    parser = DiamantParser()
    env = {}
    print("💎 Diamant Language Shell v1.0")
    
    while True:
        try:
            if len(sys.argv)>1:
                with open(sys.argv[1],"r") as f:
                    text = f.read()
                sys.argv=[]
                
            else:
                text = input('diamant > ')
        except EOFError:
            break
        if text:
            tokens = lexer.tokenize(text)
            tree = parser.parse(tokens)
            if tree:
                DiamantExecutor(tree, env)
