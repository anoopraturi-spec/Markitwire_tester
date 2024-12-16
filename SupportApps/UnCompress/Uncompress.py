import zlib

def uncompressfile(args): 
    with open(args.compressedfilePath, 'rb') as f:
        output = f.read()
        offset = output.find('\x78\x01')
        output = output[offset:]
        output = zlib.decompress(output)
        with open(args.outputfilePath, 'w') as fo:
         fo.write(output)

def main(args):
    uncompressfile(args)
    

if __name__ == '__main__':
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument('--compressedfilePath',default='', help='path of the compressed binary file')
    parser.add_argument('--outputfilePath',default='', help='path of the uncompressed output')
    args = parser.parse_args()
    main(args)