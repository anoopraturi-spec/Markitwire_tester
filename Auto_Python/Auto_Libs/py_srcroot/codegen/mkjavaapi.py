#!/usr/bin/python

""" Generate a Java wrapper for the MarkitWire API."""

import sys
import copy
import argparse
from parse_api_pycparser import Argument, parse



class JavaArgument(Argument):

    interfaces = {
            "SW_SessionStateCallbackPtr": "SessionCallback",
            "SW_DealNotifyExCallbackPtr": "DealNotifyExCallback",
            "SW_DealNotifyCallbackPtr": "DealNotifyCallback",
            "SW_BatchCallbackPtr": "BatchCallback"
            }

    def __init__(self, c_arg):
        self._c_arg = c_arg
        type_ = c_arg.type

        if type_ in [self.INT, self.ERRCODE]:
            java_type = "int"
        elif type_ == self.LONG:
            java_type = "long"
        elif type_ == self.STRING:
            java_type = "String"
        elif type_ == self.ENUM:
            java_type = "com.swapswire.sw_api." + c_arg.c_type
        elif type_ == self.CALLBACK:
            java_type = self.interfaces[c_arg.c_type]
        elif type_ == self.VOID_PTR:
            java_type = "Object"
        elif type_ == self.VOID:
            java_type = "void"
        else:
            raise ValueError("Unhandled type category: %s, %s"
                             % (type_, c_arg))

        Argument.__init__(self, c_arg.name, type_, [])
        self.java_type = java_type

    def convert_enum(self):
        if self.type == self.ENUM:
            int_arg = copy.deepcopy(self)
            int_arg.name += "_int"
            int_arg.java_type = "int"
            return int_arg
        else:
            return self


class JavaFunction(object):

    def __init__(self, cf):
        self._c_func = cf

        self.name = self.get_pretty_func_name(cf.name)

        args = cf.args
        self.lh, args = cf.pop_if_match(args, "lh")
        self.sh, args = cf.pop_if_match(args, "sh")

        _, args = cf.pop_if_match(args, "tag")

        extras = {'SW_Connect' : 'sh = out[0]',
                  'SW_Disconnect' : 'sh = -1',
                  'SW_Login' : 'lh = out[0]',
                  'SW_LoginOnBehalf' : 'lh = out[0]'}
        self.extra = extras.get(cf.name, None)

        self.out_param = None
        self.return_ = None
        out_param, args = cf.pop_out_param(args)

        # Return value is either out_param, or cf.return_, or void.
        if out_param:
            self.out_param = JavaArgument(out_param).convert_enum()
            self.out_param.name = "out"

            if not self.extra:
                self.return_ = JavaArgument(out_param)
        else:
            if cf.return_.type != Argument.ERRCODE:
                self.return_ = JavaArgument(cf.return_)

        if not self.return_:
            c_arg = Argument("ret", Argument.VOID, [])
            self.return_ = JavaArgument(c_arg)

        self.args = [JavaArgument(arg) for arg in args]

        if cf.raises_api_error:
            self.exception = "throws APIException "
        else:
            self.exception = ""


    def get_pretty_func_name(self, name):
        name = name.replace('SW_', '', 1)
        # Lower the first char only if the first word is not all capitals
        if name[1:2].islower():
            name = name[:1].lower() + name[1:]
        return name


    def __str__(self):
        return "\n".join(self.generate_interface())


    # Print the boilerplate
    def get_args_proto(self, args=None):
        args = args or self.args
        args = ['final %s %s' % (arg.java_type, arg.name) for arg in args]
        args = ', '.join(args)
        return args


    # Print the call to the real function
    def get_args_call(self):
        args = []
        if self.lh:
            args += [self.lh]
        elif self.sh:
            args += [self.sh]
        args += self.args
        if self.out_param:
            args += [self.out_param]
        args = ", ".join([arg.name for arg in args])
        return args


    # Print the call to the check function
    def get_args_check(self):
        args = ['ret', '"%s"' % self._c_func.name]
        args += [arg.name for arg in self.args]
        args = ", ".join(args)
        return args


    def convert_enums(self):
        converted_args = []
        enums = []
        for arg in self.args:
            if arg.type == Argument.ENUM:
                int_arg = arg.convert_enum()
                converted_args.append(int_arg)
                enums.append((arg, int_arg))
            else:
                converted_args.append(arg)

        return converted_args, enums


    def generate_implementation(self, convert_enum=False):

        lines = []

        args = self.args
        if convert_enum:
            int_args, enums = self.convert_enums()
            args_proto = self.get_args_proto(int_args)
        else:
            args_proto = self.get_args_proto()

        lines += [        '    // %s' % self._c_func.name,
                          '    public %s %s(%s) %s{'
                          % (self.return_.convert_enum().java_type, self.name,
                             args_proto, self.exception)]

        if convert_enum:
            for enum_arg, int_arg in enums:
                lines += ['        %s %s = %s.swigToEnum(%s);'
                          % (enum_arg.java_type, enum_arg.name,
                             enum_arg.java_type, int_arg.name)]

        if self.out_param:
            lines += [    '        final %s[] out = new %s[1];'
                          % (self.out_param.java_type, self.out_param.java_type)]

        ret = JavaArgument(self._c_func.return_)
        lines += [        '        final %s ret = %s(%s);'
                          % (ret.java_type, self._c_func.name, self.get_args_call())]

        if self.exception:
            lines += [    '        check(%s);' % self.get_args_check()]

        if self.extra:
            lines += [    '        %s;' % self.extra]

        if self.return_.type != Argument.VOID:
            if self.out_param:
                lines += ['        return out[0];']
            else:
                lines += ['        return ret;']

        lines += [        '    }', '']
        return lines


    def generate_interface(self):
        # Always use int in interface so it doesn't depend on swig.
        int_args, _ = self.convert_enums()

        lines = ['    // %s' % self._c_func.name,
                 '    public %s %s(%s) %s;'
                 % (self.return_.convert_enum().java_type, self.name,
                    self.get_args_proto(int_args), self.exception)]
        return lines




class DealNotifyDataHolder(object):
    def __init__(self):
        self.fields = [
            ("int", "lh"),
            ("Object", "clientData"),
            ("String", "brokerId"),
            ("long", "dealId"),
            ("int", "majorVer"),
            ("int", "minorVer"),
            ("int", "privateVer"),
            ("int", "side"),
            ("String", "prevDVH"),
            ("String", "dvh"),
            ("int", "newState"),
            ("String", "newStateStr"),
            ("String", "contractState"),
            ("String", "productType"),
            ("long", "tradeAttrFlags"),
            ]


    def generate_definition(self):
        template = """
    public static class DealNotifyDataHolder {
        %s
        %s
        %s
    }
"""
        return template % (
            self._generate_field_declarations(),
            self._generate_constructor(),
            self._generate_getters(),
            )


    def _generate_field_declarations(self):
        fields = ["%s %s;" % (java_type, field)
                  for java_type, field in self.fields]
        fields = "\n        ".join(fields)
        return fields


    def _generate_constructor(self):
        template = """
        public DealNotifyDataHolder(
                %s) {
            %s
        }
        """
        fields = ["%s %s" % (java_type, field)
                  for java_type, field in self.fields]
        fields = ",\n                ".join(fields)

        assignments = ["this.%s = %s;" % (field, field)
                  for java_type, field in self.fields]
        assignments = "\n            ".join(assignments)

        return template % (fields, assignments)


    def _generate_getters(self, ):
        template = """
        public %(type)s get%(cap_field)s() {
            return %(field)s;
        }
        """

        getters = [template % {
                   "type": java_type,
                   "cap_field": field[:1].capitalize() + field[1:],
                   "field": field,
                   }
                   for java_type, field in self.fields]
        getters = "".join(getters)
        return getters


class JavaAPIGenerator(object):

    _header = ""
    _footer = ""


    def __init__(self, ostream, gcc_path):
        self._ostream = ostream
        self._gcc_path = gcc_path


    def _generate_method(self, f):
        raise NotImplementedError


    def run(self, api_headers, srcRoot=None):
        self._ostream.write('%s\n' % (self._header))

        lines = []
        # Write the implementation of each method wrapping the API
        for func in parse(api_headers, srcRoot, self._gcc_path):
            if func.name in [
                    'SW_QueryDeals',
                    'SW_ExtractDeals',
                    'SW_DealGetIDVersionsAndSide',
                    'SW_RegisterDealNotifyExCallback',
                    'SW_DealNotifyCallback',
                    'SW_BatchCallback',
                    'SW_AllocateString',
                    'SW_ReleaseString',
                    'SW_DealNotifyExCallback',
                    'DSQUERYHANDLER',
                    ]:
                # These functions are hardcoded in _header and _footer.
                continue
            func = JavaFunction(func)
            lines += self._generate_method(func)

        lines += ['']
        lines = '\n'.join(lines)
        self._ostream.write(lines)

        self._ostream.write('%s\n' % (self._footer))


class JavaAPIImplementationGenerator(JavaAPIGenerator):

    _header = """\
package com.swapswire.util;

import java.util.logging.Logger;
import java.util.logging.Level;
import com.swapswire.sw_api.SW_DealNotifyData;
import static com.swapswire.sw_api.SWAPILinkModule.*;
import static com.swapswire.sw_api.SWAPILinkModuleConstants.*;
/*
 ***
 *** GENERATED FROM sw_api_inc/sw_api.h - DO NOT EDIT  ***
 ***
 */
public class APISession implements APISessionInterface {

    protected static final Logger logger = Logger.getLogger(APISession.class.getName());
    protected static IllegalStateException ex = null;

    protected int lh;
    protected int sh;

"""

    _footer = """
    static {
        logger.info("Loading MW API shared library");
        try {
            logger.fine("Loading MWAPI shared library");
            System.loadLibrary("SWAPILink");
            logger.fine("MWAPI shared library successfully loaded");
        } catch (final UnsatisfiedLinkError ex) {
            logger.severe("Failed to load MWAPI shared library: \\n" + ex.toString() );
            APISession.ex = new IllegalStateException(ex);
        }
    }

    public APISession() {
        if (ex != null) {
            logger.severe("Previously failed to load MWAPI shared library: \\n" + ex.toString() );
            throw ex;
        }
    }

    public void check(final int errorCode, final Object...args) throws APIException {
        logger.log(Level.FINE, "MW function called returned " + errorCode, args);
        if (errorCode < SWERR_Success) {
            final String[] errorMsg = new String[1];
            SW_GetLastErrorSpecificsEx(errorMsg);
            throw new APIException(errorCode, errorMsg[0], args);
        }
    }

    public Logger getLogger() {
        return logger;
    }

    public int getLoginHandle() {
        return lh;
    }

    public int getSessionHandle() {
        return sh;
    }

    public interface SW_DealNotifyExCallback {
        public void dealNotifyExCallback(SW_DealNotifyData data);
    }

    // SW_RegisterDealNotifyExCallback
    public void registerDealNotifyExCallback(final DealNotifyExCallback cfunc) throws APIException {
        final int ret = SW_RegisterDealNotifyExCallback(lh,
                new SW_DealNotifyExCallback() {
                    public void dealNotifyExCallback(SW_DealNotifyData data) {
                        cfunc.dealNotifyExCallback(
                            new DealNotifyDataHolder(
                                    data.getLh(),
                                    data.getClientData(),
                                    data.getBrokerId(),
                                    data.getDealId(),
                                    data.getMajorVer(),
                                    data.getMinorVer(),
                                    data.getPrivateVer(),
                                    data.getSide(),
                                    data.getPrevDVH(),
                                    data.getDvh(),
                                    data.getNewState().swigValue(),
                                    data.getNewStateStr(),
                                    data.getContractState(),
                                    data.getProductType(),
                                    data.getTradeAttrFlags()
                            )
                        );
                    }
                }
            );
        check(ret, "SW_RegisterDealNotifyExCallback", cfunc);
    }

    // SW_DealGetIDVersionsAndSide
    public DealVersionsAndSide dealGetIDVersionsAndSide(final String dealVersionHandle) throws APIException {
        final long[] dealID = new long[1];
        final int[] majorVersion = new int[1];
        final int[] privateVersion = new int[1];
        final int[] side = new int[1];
        final int ret = SW_DealGetIDVersionsAndSide(lh, dealVersionHandle, dealID, majorVersion, privateVersion, side);
        check(ret, "SW_DealGetIDVersionsAndSide", dealVersionHandle);
        return new DealVersionsAndSide(dealID[0], majorVersion[0], privateVersion[0], side[0]);
    }

    // SW_QueryDeals
    public String queryDeals(final String queryXML, final QueryCallback qc) throws APIException {
        final String[] out = new String[1];
        final int ret = SW_QueryDeals(lh, queryXML, out, qc);
        check(ret, "SW_QueryDeals", qc);
        return out[0];
    }

    // SW_ExtractDeals
    public ExtractResult extractDeals(final String dvhs, final String columns, final long reserved) throws APIException {
        final String[] csvResult = new String[1];
        final String[] failures = new String[1];
        final int ret = SW_ExtractDeals(lh, dvhs, columns, reserved, csvResult, failures);
        check(ret, "SW_ExtractDeals", dvhs, columns, reserved , csvResult, failures);
        return new ExtractResult(csvResult[0], failures[0]);
    }
}
"""

    def _generate_method(self, f):
        lines = []
        lines += f.generate_implementation()
        if any(arg.type == Argument.ENUM for arg in f.args):
            lines += f.generate_implementation(convert_enum = True)
        return lines


class JavaAPIInterfaceGenerator(JavaAPIGenerator):

    _header = """\
package com.swapswire.util;

import java.util.logging.Logger;
/*
 ***
 *** GENERATED FROM sw_api_inc/sw_api.h - DO NOT EDIT  ***
 ***
 */
public interface APISessionInterface {

    public interface SessionCallback {
        void sessionCallback(int sessionHandle, Object tag, int code);
    }

    public interface QueryCallback {
        int queryCallback(int loginHandle, Object tag, String result, int code);
    }

    public interface BatchCallback {
        int queryCallback(int loginHandle, Object tag, String result);
    }

    public interface DealNotifyCallback {
        void dealNotifyCallback(int lh,
            Object clientData,
            String brokerId,
            long dealId,
            int majorVer,
            int minorVer,
            int privateVer,
            int side,
            String prevDVH,
            String dvh,
            int newState,
            String newStateStr,
            String contractState,
            String productType);
    }

    %(DealNotifyDataHolderDefinition)s

    public interface DealNotifyExCallback {
        void dealNotifyExCallback(DealNotifyDataHolder data);
    }

    // SW_RegisterDealNotifyExCallback
    public void registerDealNotifyExCallback(final DealNotifyExCallback cfunc) throws APIException;

    public static class APIException extends Exception {

        public static final long serialVersionUID = 0L;

        public final Object[] args;
        public final String errorMsg;
        public final int errorCode;

        public APIException(final int errorCode, final String errorMsg, final Object... args) {
            this.args = args;
            this.errorCode = errorCode;
            this.errorMsg = errorMsg;
        }

        public int getErrorCode() {
            return this.errorCode;
        }

        public String getErrorMsg() {
            return errorMsg;
        }

        public Object[] getArgs() {
            return args;
        }

        @Override
        public String getMessage() {
            final StringBuilder sb = new StringBuilder();
            sb.append("Failed with errorCode " + errorCode + " \\n");
            sb.append("Error specifics: " + errorMsg + " \\n");
            for (final Object o: args) {
                sb.append("Args ->" + o + "\\n");
            }
            return sb.toString();
        }
    }

    public static class DealVersionsAndSide {
        public final long dealID;
        public final int majorVersion;
        public final int privateVersion;
        public final int side;
        public DealVersionsAndSide(final long dealID, final int majorVersion, final int privateVersion, final int side) {
            this.dealID = dealID;
            this.majorVersion = majorVersion;
            this.privateVersion = privateVersion;
            this.side = side;
        }
    }

    public static class ExtractResult {
        public final String csvResult;
        public final String failures;
        public ExtractResult(final String csvResult, final String failures) {
            this.csvResult = csvResult;
            this.failures = failures;
        }
    }
""" % {"DealNotifyDataHolderDefinition": DealNotifyDataHolder().generate_definition()}

    _footer = """

    // SW_DealGetIDVersionsAndSide
    public DealVersionsAndSide dealGetIDVersionsAndSide(final String dealVersionHandle) throws APIException;

    // SW_QueryDeals
    public String queryDeals(final String queryXML, final QueryCallback qc) throws APIException;

    // SW_ExtractDeals
    public ExtractResult extractDeals(final String dvhs, final String columns, final long reserved) throws APIException;

    public void check(final int errorCode, final Object...args) throws APIException;
    public int getLoginHandle();
    public int getSessionHandle();
    public Logger getLogger();
}

"""

    def _generate_method(self, f):
        return f.generate_interface()


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("api_headers", type=str, nargs="+",
                        help='a list of C header files')
    parser.add_argument("out", type=str,
                        help="output java file")
    parser.add_argument("--gcc", type=str, default=None,
                        help="Path to gcc")
    parser.add_argument("--srcRoot", type=str,
                        help="Source tree root")
    parser.add_argument("--interface", action="store_true", default=False,
                        help="generate java interface")
    args = parser.parse_args(sys.argv[1:])

    import dependencies
    deps = args.api_headers + [__file__]
    if not dependencies.IsTargetOutOfDate([args.out], deps):
        print 'Source files unchanged, skipping generation of %s' % args.out
        sys.exit(0)

    with open(args.out, "w") as out_file:
        if args.interface:
            generator = JavaAPIInterfaceGenerator(out_file, args.gcc)
        else:
            generator = JavaAPIImplementationGenerator(out_file, args.gcc)

        try:
            generator.run(args.api_headers, args.srcRoot)
        except Exception as e:
            import os
            out_file.close()
            os.remove(args.out)
            raise

