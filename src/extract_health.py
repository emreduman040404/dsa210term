"""Extract the needed records from an Apple Health export into a CSV file.

Usage: python src/extract_health.py data/raw/export.zip data/raw/records.csv
"""
import csv
import sys
import xml.etree.ElementTree as ET
import zipfile

PREFIX = "HKQuantityTypeIdentifier"
WANTED = {"StepCount", "WalkingSpeed", "HeadphoneAudioExposure",
          "WalkingAsymmetryPercentage"}


def extract(zip_path, csv_path):
    counts = dict.fromkeys(sorted(WANTED), 0)
    with zipfile.ZipFile(zip_path) as archive, \
         archive.open("apple_health_export/export.xml") as xml_file, \
         open(csv_path, "w", newline="", encoding="utf-8") as out:
        writer = csv.writer(out)
        writer.writerow(["type", "start", "end", "value", "unit"])
        root = None
        # The XML is about 250 MB, so read it piece by piece.
        for event, element in ET.iterparse(xml_file, events=("start", "end")):
            if root is None:
                root = element
            if event == "end" and element.tag == "Record":
                kind = element.get("type").replace(PREFIX, "")
                if kind in WANTED:
                    writer.writerow([kind] + [element.get(k) for k in
                                    ("startDate", "endDate", "value", "unit")])
                    counts[kind] += 1
                root.clear()  # free memory
    return counts


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    for kind, count in extract(sys.argv[1], sys.argv[2]).items():
        print(f"{kind}: {count}")
