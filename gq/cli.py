import argparse
import json
import sys
from gq.core import eval_query

def main():
    parser = argparse.ArgumentParser(description="gq: lightweight JSON query tool")
    parser.add_argument("query", help="Query string, e.g. .foo.bar[0]")
    parser.add_argument("file", nargs="?", type=argparse.FileType("r"), default=sys.stdin, help="JSON input file (default: stdin)")

    args = parser.parse_args()

    data = json.load(args.file)
    result = eval_query(args.query, data)

    json.dump(result, sys.stdout, indent=2)
    print()

if __name__ == "__main__":
    main()