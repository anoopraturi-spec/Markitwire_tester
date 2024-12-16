import copy

import pycparser
from pycparser import c_ast



class Argument(object):

    OTHER = 0
    ERRCODE = 1
    INT = 2
    LONG = 3
    STRING = 4
    ENUM = 5
    VOID = 6
    VOID_PTR = 7

    def __init__(self, name, type_, quals):
        self.name = name
        self.type = type_
        self.quals = sorted(quals, reverse=True)


    def __repr__(self):
        return str(self)

    def __str__(self):
        return " ".join(self.quals + [self.type, self.name])


class CArgument(Argument):


    typedefs = {}


    @staticmethod
    def add_typedef(el):
        typedef = CArgument(el)
        CArgument.typedefs[el.name] = typedef


    def to_primitive(self):
        if self.type in self.typedefs:
            typedef = self.typedefs[self.type]
            primitive_type = typedef.type
            primitive_quals = typedef.quals + self.quals
        else:
            primitive_type = self.type
            primitive_quals = self.quals
        return Argument(self.name, primitive_type, primitive_quals)


    def __init__(self, el, name=""):
        type_, quals = self._parse_pyc_element(el, [])
        Argument.__init__(self, name, type_, quals)
        self.type_cat = self._get_type_cat()


    def _get_type_cat(self):
        primitive = self.to_primitive()

        if self.type == "SW_ErrCode":
            return self.ERRCODE

        elif primitive.type in ["int", "unsigned"]:
            return self.INT

        elif primitive.type == "long":
            return self.LONG

        elif primitive.type == "char" and "*" in primitive.quals:
            return self.STRING

        elif "enum" in primitive.quals:
            return self.ENUM

        elif primitive.type == "void":
            if  "*" in primitive.quals:
                return self.VOID_PTR
            else:
                return self.VOID

        else:
            return self.OTHER


    @staticmethod
    def _parse_pyc_element(el, quals):

        if isinstance(el, c_ast.IdentifierType):
            return el.names[0], quals

        elif isinstance(el, c_ast.Enum):
            quals.append("enum")
            return el.name, quals

        elif isinstance(el, c_ast.Struct):
            # Not parsing further.
            return "struct", quals
            
        elif isinstance(el, c_ast.PtrDecl):
            quals.append("*")

        elif isinstance(el, c_ast.TypeDecl):
            quals += el.quals

        elif isinstance(el, c_ast.Typedef):
            pass

        elif isinstance(el, (c_ast.Decl, c_ast.FuncDecl)):
            pass

        else:
            raise ValueError("Unhandled element: %s" % el)

        return CArgument._parse_pyc_element(el.type, quals)


class CFunction(object):

    def __init__(self, el):

        self.name = el.name

        if el.type.args:
            args = [CArgument(arg, arg.name) for arg in el.type.args.params]
        else:
            args = []

        self.args = args
        self.return_type = CArgument(el.type)


    def __str__(self, primitive=False):
        if primitive:
            return_type = self.return_type.to_primitive()
            args = [str(arg.to_primitive()) for arg in self.args]
        else:
            return_type = self.return_type
            args = [str(arg) for arg in self.args]

        return "%25s %s(%s)" % (return_type, self.name, ", ".join(args))


    def pop_if_match(self, args, name):
        if args and args[0].name == name:
            return args[0], args[1:]
        else:
            return None, args


    def pop_out_param(self, args):
        if args and "_out" in args[-1].name:
            out_param = args[-1]
            out_param.name = ""
            return out_param, args[:-1]
        else:
            return None, args


    @property
    def arg_list(self):
        return ", ".join([str(arg) for arg in self.args])



class PythonArgument(Argument):
    def __init__(self, c_arg):
        if c_arg.type_cat in [self.INT, self.ENUM]:
            type_ = "int"
            self.type_func = int
        elif c_arg.type_cat == self.LONG:
            type_ = "long"
            self.type_func = long
        elif c_arg.type_cat == self.ERRCODE:
            type_ = ""
            self.type_func = int
        elif c_arg.type_cat == self.STRING:
            type_ = "str"
            self.type_func = str
        else:
            type_ = "OTHER"
            self.type_func = lambda x: x
            

        Argument.__init__(self, c_arg.name, type_, [])


    def __str__(self):
        return self.name


class PythonFunction(CFunction):

    def __init__(self, el):
        cf = CFunction(el)
        self._c_function = cf

        args = cf.args
        self.lh, args = cf.pop_if_match(args, "lh")
        self.sh, args = cf.pop_if_match(args, "sh")

        _, args = cf.pop_if_match(args, "tag")

        out_param, args = cf.pop_out_param(args)

        self.name = cf.name.replace("SW_", "")

        self.args = [PythonArgument(arg) for arg in args]


        return_type = out_param or cf.return_type
        self.return_type = PythonArgument(return_type)


    def __str__(self):
        return "%25s def %s(%s)" % ("", self.name, self.arg_list)


class JavaArgument(Argument):
    def __init__(self, c_arg):

        if c_arg.type_cat in [self.INT, self.LONG, self.ENUM]:
            type_ = "int"
        elif c_arg.type_cat == self.ERRCODE:
            type_ = ""
        elif c_arg.type_cat == self.STRING:
            type_ = "String"
        else:
            type_ = "OTHER"

        Argument.__init__(self, c_arg.name, type_, [])


class JavaFunction(PythonFunction):
    def __init__(self, el):
        cf = CFunction(el)
        self._c_function = cf

        args = cf.args
        self.lh, args = cf.pop_if_match(args, "lh")
        self.sh, args = cf.pop_if_match(args, "sh")

        _, args = cf.pop_if_match(args, "tag")

        out_param, args = cf.pop_out_param(args)

        self.name = cf.name.replace("SW_", "")

        self.args = [JavaArgument(arg) for arg in args]

        if cf.return_type.type_cat == Argument.ERRCODE:
            self.exception = " throws APIException"
        else:
            self.exception = ""

        return_type = out_param or cf.return_type
        self.return_type = JavaArgument(return_type)


    def __str__(self):
        return "%25s %s(%s) %s" % (self.return_type, self.name,
                                   self.arg_list, self.exception)



def parse_api(header):
    header = pycparser.parse_file(header)

    for el in header.children():
        if not isinstance(el.type, c_ast.FuncDecl):
            CArgument.add_typedef(el)

    all_funcs = {}
    for el in header.children():

        if isinstance(el.type, c_ast.FuncDecl):
#            cf = CFunction(el)
#            print cf
#            print cf.__str__(primitive=True)

            pf = PythonFunction(el)
#            print pf

#            jf = JavaFunction(el)
#            print jf
            all_funcs[pf.name] = pf
    return all_funcs


def convert_args(func_name, args_array):
    func_name = str(func_name)
    pf = all_funcs[func_name]

    ret_args = []

    for passed_arg, spec_arg in zip(args_array, pf.args):
        passed_arg_name, passed_arg_value = passed_arg
#        print func_name, passed_arg, spec_arg.type, spec_arg.name

        if spec_arg.name != passed_arg_name:
            raise ValueError("Argument name not matched: %s, %s"
                             % (spec_arg.name, passed_arg_name))
        arg = spec_arg.type_func(passed_arg_value)
        ret_args.append(arg)

    return ret_args

#if __name__ == "__main__":
#sw_api_header = "sw_api.h"
sw_api_header = r"C:\PyCOM\qtp\sw_api.h"
all_funcs = parse_api(sw_api_header)
#for name, func in all_funcs.items():
#    print name, func
