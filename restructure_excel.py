import pandas as pd
import os
import re

INPUT_FOLDER = r"C:\Users\HP\PycharmProjects\PythonProject3\PYTHON PROJECT\Host data"
OUTPUT_FILE = r"C:\Users\HP\PycharmProjects\PythonProject3\EXCEL\clean_patients_combined.xlsx"

#  REGEX
ip_pattern = re.compile(r"\d{2,4}/\d{3,}(/\d+)?")
date_pattern = re.compile(r"\d{1,2}/\d{1,2}/\d{2,4}")
doctor_pattern = re.compile(r"Dr\.?\s*[A-Za-z ]+")

records = []

current_ip = ""
current_name = ""
current_doctor = ""
current_date = ""

# PROCESS FILES
for file in os.listdir(INPUT_FOLDER):
    if not file.endswith(".xlsx") or file.startswith("~$"):
        continue

    print(f"Reading: {file}")
    df = pd.read_excel(os.path.join(INPUT_FOLDER, file), dtype=str, header=None)
    df = df.fillna("")

    for cell in df.values.flatten():
        cell = cell.strip()
        if not cell:
            continue

        #IP (can be multi-line)
        if ip_pattern.fullmatch(cell):
            # Save previous patient
            if current_ip and current_name:
                records.append({
                    "IP Number": current_ip,
                    "Name": current_name.strip(),
                    "Doctor": current_doctor,
                    "Date": current_date
                })

            current_ip = cell
            current_name = ""
            current_doctor = ""
            continue

        # DATE (applies to following patients)
        date_match = date_pattern.search(cell)
        if date_match:
            current_date = date_match.group()
            continue

        doc_match = doctor_pattern.search(cell)
        if doc_match:
            current_doctor = doc_match.group()
            continue

        #  NAME + ADDRESS (merge into ONE)
        if current_ip:
            if current_name:
                current_name += " " + cell   # append address
            else:
                current_name = cell
            continue

#  SAVE LAST RECORD
if current_ip and current_name:
    records.append({
        "IP Number": current_ip,
        "Name": current_name.strip(),
        "Doctor": current_doctor,
        "Date": current_date
    })

#  CREATE DATAFRAME
out_df = pd.DataFrame(records)

# Forward-fill Date
out_df["Date"] = out_df["Date"].replace("", pd.NA)
out_df["Date"] = out_df["Date"].ffill()

#  COMBINE EVERY 2 RECORDS
for i in range(0, len(out_df), 2):
    first = out_df.iloc[i]
    if i+1 < len(out_df):
        second = out_df.iloc[i+1]
    else:
        second = pd.Series({"IP Number": "", "Name": "", "Doctor": "", "Date": ""})

    combined_records.append({
        "IP 1": first["IP Number"],
        "IP 2": second["IP Number"],
        "Patient 1": first["Name"],
        "Patient 2": second["Name"],
        "Doctor 1": first["Doctor"],
        "Doctor 2": second["Doctor"],
        "Date 1": first["Date"],
        "Date 2": second["Date"]
    })
#  SAVE OUTPUT
combined_df = pd.DataFrame(combined_records)
combined_df.to_excel(OUTPUT_FILE, index=False)

print("\n✅ CLEAN AND COMBINED PATIENT FILE CREATED SUCCESSFULLY")
print("📁 Saved at:", OUTPUT_FILE)