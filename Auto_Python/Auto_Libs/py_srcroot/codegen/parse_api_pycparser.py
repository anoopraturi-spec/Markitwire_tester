import copy
import pycparser
import os
from pycparser import c_ast

def parse(headers, srcRoot=None, gcc_path=None):
    # For windows we call this with a src root so we can specify include dirs
    includeDirs = []
    if srcRoot:
        includeDirs = [r'sw_api_inc', r'py_srcroot/codegen/pycparser_utils/fake_libc_include']
        includeDirs = ["-I" + os.path.abspath(os.path.join(srcRoot, dir)) for dir in includeDirs]

    for header in headers:

        if gcc_path:
            # Fox Unix, use gcc -E instead of cpp - the former is
            # defined and passed in from makefile.
            header = pycparser.parse_file(header, use_cpp=True,
                    cpp_path=gcc_path, cpp_args='-E')
        else:
            # For windows...
            header = pycparser.parse_file(header, use_cpp=True,
                    cpp_args=includeDirs)

        for el in header.children():
            if not isinstance(el.type, c_ast.FuncDecl):
                CArgument.add_typedef(el)

        for el in header.children():
            if isinstance(el.type, c_ast.FuncDecl):
                func = CFunction(el)
                yield func


class Argument(object):

    UNKNOWN = 0
    ERRCODE = 1
    INT = 2
    LONG = 3
    STRING = 4
    ENUM = 5
    VOID = 6
    VOID_PTR = 7
    CALLBACK = 8

    def __init__(self, name, type_, quals):
        self.name = name
        self.type = type_
        self.quals = sorted(quals, reverse=True)

    def __repr__(self):
        return str(self)

    def __str__(self):
        return self.name


class CArgument(Argument):

    _callback_types = [
            "SW_SessionStateCallbackPtr",
            "SW_DealNotifyExCallbackPtr",
            "SW_DealNotifyCallbackPtr",
            "SW_BatchCallbackPtr",
            ]

    typedefs = {}

    @staticmethod
    def add_typedef(el):
        typedef = CArgument(el)
        CArgument.typedefs[el.name] = typedef


    def to_primitive(self):
        if self.c_type in self.typedefs:
            typedef = self.typedefs[self.c_type]
            return copy.deepcopy(typedef)
        else:
            return self


    def __init__(self, el, name=""):
        self.c_type, self.quals = self._parse_pyc_element(el, [])
        primitive = self.to_primitive()

        if self.c_type == "SW_ErrCode":
            type_ = self.ERRCODE

        elif primitive.c_type in ["int", "unsigned"]:
            type_ = self.INT

        elif primitive.c_type == "long":
            type_ = self.LONG

        elif primitive.c_type == "char" and "*" in primitive.quals:
            type_ = self.STRING

        elif "enum" in primitive.quals:
            type_ = self.ENUM

        elif self.c_type in self._callback_types:
            type_ = self.CALLBACK

        elif primitive.c_type == "void":
            if  "*" in primitive.quals:
                type_ = self.VOID_PTR
            else:
                type_ = self.VOID

        else:
            type_ = self.UNKNOWN

        Argument.__init__(self, name, type_, self.quals)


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

    _returns_integer = [
        'SW_DealGetBrokerRevisionNumber',
        'SW_GetLibraryVersion',
        'SW_GetActiveDealCount',
        'SW_DealGetBrokerContractVersionNumber',
        ]

    def __init__(self, el):

        self.name = el.name

        if el.type.args:
            args = [CArgument(arg, arg.name) for arg in el.type.args.params]
        else:
            args = []

        self.args = args
        self.return_ = CArgument(el.type)

        self.raises_api_error = self.return_.type == Argument.ERRCODE

        if self.name in self._returns_integer:
            self.return_.c_type = "int"
            self.return_.type = Argument.INT


    def __str__(self):
        return_type = self.return_
        args = [str(arg) for arg in self.args]
        return "%s %s(%s)" % (return_type, self.name, ", ".join(args))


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


class PythonArgument(Argument):
    def __init__(self, c_arg):
        if c_arg.type in [self.INT, self.ENUM, self.ERRCODE]:
            self.python_type = int
        elif c_arg.type == self.LONG:
            self.python_type = long
        elif c_arg.type == self.STRING:
            self.python_type = str
        else:
            self.python_type = lambda x: x
        Argument.__init__(self, c_arg.name, c_arg.type, [])


    def __str__(self):
        return self.name


class PythonFunction(CFunction):

    def __init__(self, cf):
        self._c_func = cf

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
        return "%25s def %s(%s)" % ("", self.name, ", ".join(self.args))


class PythonAPI(object):

    def __init__(self, api_headers):
        self.all_funcs = {func.name: PythonFunction(func)
                          for func in parse(api_headers)}


    def convert_args(self, func_name, args_array):
        pf = self.all_funcs[str(func_name)]
        ret_args = []

        for passed_arg, spec_arg in zip(args_array, pf.args):
            passed_arg_name, passed_arg_value = passed_arg

            if spec_arg.name != passed_arg_name:
                raise ValueError("Argument name not matched: %s, %s"
                                 % (spec_arg.name, passed_arg_name))
            arg = spec_arg.c_type_func(passed_arg_value)
            ret_args.append(arg)

        return ret_args


if __name__ == "__main__":
    sw_api_header = "sw_api.h"
    parser = APIParser(sw_api_header)
    for name, func in parser.functions:
        print func
