#!/usr/bin/env python3

import csv
import json


def main():
    input_csv = "results.csv"
    output_csv = "final_results.csv"

    with open(input_csv, mode="r", encoding="utf-8") as infile, open(
        output_csv, mode="w", encoding="utf-8", newline=""
    ) as outfile:

        # Initialize CSV readers/writers
        reader = csv.DictReader(
            infile,
            fieldnames=["matriculationNumber", "tag", "log"],
            quotechar='"',
            delimiter=",",
        )

        # Write header in the new CSV
        writer = csv.writer(outfile)
        writer.writerow(["matriculationNumber", "a1points", "a2points", "totalpoints"])

        # Skip or check the first line if it is a header
        header = next(reader)
        if (
            header["matriculationNumber"] != "matriculationNumber"
            or header["tag"] != "tag"
            or header["log"] != "log"
        ):
            # The first row wasn't actually a header
            # so process it as data and then continue
            process_row(header, writer)

        # Process the rest of the rows
        for row in reader:
            process_row(row, writer)


def process_row(row, writer):
    """
    For a single row, parse the JSON from row["log"],
    find subtask 'a1' and subtask 'a2', sum their publicLog points,
    then write one line to the output CSV.
    """
    matric = row["matriculationNumber"]
    log_data = row["log"]

    # Attempt to parse the JSON from the log column
    try:
        data = json.loads(log_data)
    except json.JSONDecodeError:
        # If we can't parse, skip or log an error
        print(f"Could not parse JSON for matric {matric}, skipping.")
        return

    # data should be a list of subtask objects
    # We'll gather points for a1 and a2
    a1_points = 0.0
    a2_points = 0.0

    for subtask in data:
        name = subtask.get("name", "")
        public_log = subtask.get("publicLog", [])

        # Sum points only if passed == True
        # (Adjust logic if partial points are possible even when passed==False)
        total_subtask_points = sum(
            t["points"] for t in public_log if t.get("passed", False)
        )

        if name == "a1":
            a1_points += total_subtask_points
        elif name == "a2":
            a2_points += total_subtask_points

    total_points = a1_points + a2_points

    # Write out to the new CSV: matriculationNumber, a1points, a2points, totalpoints
    writer.writerow([matric, a1_points, a2_points, total_points])


if __name__ == "__main__":
    main()
