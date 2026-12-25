import configparser
import sys

from gateway.parser import parse


def main(path):
    config = configparser.ConfigParser()
    config.read("config/gateway.ini")
    limits = config["limits"]
    for text in open(path):
        try:
            r = parse(text)
        except ValueError as e:
            print("skipped:", text.strip(), e)
            continue
        top = float(limits[r["kind"] + "_max"])
        flag = " HIGH" if r["value"] > top else ""
        print(r["device"], r["kind"], r["value"], flag)


if __name__ == "__main__":
    main(sys.argv[1])
