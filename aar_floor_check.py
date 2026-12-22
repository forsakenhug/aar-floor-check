"""Check an AAR's declared Android minimum API against the expected floor."""
import argparse
import sys
import xml.etree.ElementTree as ET
from zipfile import BadZipFile, ZipFile

MIN_SDK = "{http://schemas.android.com/apk/res/android}minSdkVersion"


def declared_floor(path):
    with ZipFile(path) as aar:
        entries = [i for i in aar.infolist() if i.filename == "AndroidManifest.xml"]
        if len(entries) != 1 or entries[0].file_size > 1024 * 1024:
            raise ValueError("expected exactly one AndroidManifest.xml no larger than 1 MiB")
        data = aar.read(entries[0]).decode("utf-8-sig")
    if "<!DOCTYPE" in data:
        raise ValueError("expected a plain manifest without a document type")
    root = ET.fromstring(data)
    if root.tag != "manifest":
        raise ValueError("expected a manifest XML root")
    sdk = root.findall("uses-sdk")
    if len(sdk) > 1:
        raise ValueError("duplicate uses-sdk entries")
    value = sdk[0].get(MIN_SDK) if sdk else None
    if value is None:
        return None
    if not value.isascii() or not value.isdecimal() or len(value) > 9 or int(value) < 1:
        raise ValueError(f"minSdkVersion is not a numeric API level: {value!r}")
    return int(value)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("aar")
    parser.add_argument("--expected", type=int, required=True)
    args = parser.parse_args()
    if args.expected < 1:
        parser.error("--expected must be positive")
    try:
        actual = declared_floor(args.aar)
    except (BadZipFile, ET.ParseError, OSError, ValueError, RuntimeError, NotImplementedError) as exc:
        print(f"Cannot read AAR manifest: {exc}", file=sys.stderr)
        return 2
    if actual != args.expected:
        declared = "not declared" if actual is None else f"API {actual}"
        print(f"minSdkVersion {declared}; expected API {args.expected}", file=sys.stderr)
        return 1
    print(f"Declared minSdkVersion: API {actual}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
