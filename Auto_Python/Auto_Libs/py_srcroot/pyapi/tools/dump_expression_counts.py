from sync_refresh import SendTelemetryCommand

""" Force a tms server to dump its expression counters for profiling """

if __name__ == "__main__":
    loop = False
    SendTelemetryCommand('DumpExpressionCounts', loop)

