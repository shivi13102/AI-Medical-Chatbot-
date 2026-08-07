import json
import os
import pandas as pd

def parse_json_safely(raw_json):
    """Safely parse JSON string into python dict."""
    if isinstance(raw_json, dict):
        return raw_json
    try:
        return json.loads(raw_json)
    except Exception:
        return {}

def json_to_readable_text(filename, doc_type, json_data):
    """
    Converts ground truth JSON data into a clean, human-readable medical text document
    suitable for vector embeddings and LLM context.
    """
    data = parse_json_safely(json_data)
    
    hospital = data.get("hospital", {})
    patient = data.get("patient", {})
    diagnosis = data.get("diagnosis", "N/A")
    icd_10 = data.get("icd_10", "N/A")
    hospital_course = data.get("hospital_course", "N/A")
    procedures = data.get("procedures", [])
    medications = data.get("medications", [])
    insurance = data.get("insurance", "N/A")
    financials = data.get("financials", {})

    # Format procedures
    proc_lines = []
    for proc in procedures:
        desc = proc.get("desc", "Procedure")
        cpt = proc.get("cpt", "")
        price = proc.get("price", 0)
        proc_lines.append(f"  - {desc} (CPT: {cpt}): ${price}")
    proc_str = "\n".join(proc_lines) if proc_lines else "  - None listed"

    # Format medications
    med_lines = [f"  - {m}" for m in medications]
    med_str = "\n".join(med_lines) if med_lines else "  - None listed"

    # Format financials
    tot = financials.get("total_charges", 0)
    adj = financials.get("insurance_adjustment", 0)
    resp = financials.get("patient_responsibility", 0)
    financial_str = f"Total Charges: ${tot} | Insurance Adjustment: ${adj} | Patient Responsibility: ${resp}"

    text_doc = f"""DOCUMENT METADATA:
Filename: {filename}
Document Type: {doc_type.upper()}

HOSPITAL INFORMATION:
Name: {hospital.get('name', 'N/A')}
Address: {hospital.get('address', 'N/A')}
NPI: {hospital.get('npi', 'N/A')}

PATIENT INFORMATION:
Name: {patient.get('name', 'N/A')}
Date of Birth: {patient.get('dob', 'N/A')}
MRN: {patient.get('mrn', 'N/A')}

CLINICAL DIAGNOSIS:
Diagnosis: {diagnosis}
ICD-10 Code: {icd_10}

HOSPITAL COURSE:
{hospital_course}

PROCEDURES PERFORMED:
{proc_str}

PRESCRIBED MEDICATIONS:
{med_str}

INSURANCE & FINANCIALS:
Insurance Provider: {insurance}
{financial_str}
"""
    return text_doc.strip()

def load_all_documents(data_dir):
    """
    Loads discharge_summaries_ground_truth.csv and medical_bills_ground_truth.csv
    and converts each row into a structured document dict.
    """
    documents = []
    csv_configs = [
        ("discharge_summaries_ground_truth.csv", "discharge_summary"),
        ("medical_bills_ground_truth.csv", "bill")
    ]

    for csv_file, default_type in csv_configs:
        file_path = os.path.join(data_dir, csv_file)
        if not os.path.exists(file_path):
            print(f"Warning: CSV file not found at {file_path}")
            continue

        df = pd.read_csv(file_path)
        for _, row in df.iterrows():
            fname = str(row['filename'])
            dtype = str(row.get('document_type', default_type))
            raw_json = row['json_data']
            
            readable_text = json_to_readable_text(fname, dtype, raw_json)
            parsed_data = parse_json_safely(raw_json)

            documents.append({
                "filename": fname,
                "document_type": dtype,
                "text": readable_text,
                "json_data": parsed_data
            })

    return documents
