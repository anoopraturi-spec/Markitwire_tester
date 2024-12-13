import csv


def writeToCSV(csvFile, data, header=False, outHeader=None, mode='wb+'):
    with open(csvFile, mode) as f:
        writer = csv.DictWriter(f, delimiter=',', fieldnames=header)
        if outHeader:
            writer.writeheader()
        for item in data:
            writer.writerow(item)


def str2bool(v):
    return v.lower() in ("yes", "true", "t", "1")
