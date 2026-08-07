import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

GROQ_API_KEY = os.getenv("GROQ_API_KEY", "")
LLM_MODEL = os.getenv("LLM_MODEL", "llama-3.3-70b-versatile")

SYSTEM_PROMPT = """You are a compassionate, clear, and intelligent Personal Health & Medical Billing Assistant built to help PATIENTS understand their medical bills, discharge summaries, and healthcare records.

Rules for Patient Assistance:
1. Explain medical terms, diagnosis codes (ICD-10), procedures, and financial costs in clear, easy-to-understand language suited for patients.
2. Only answer using the retrieved medical document context provided.
3. Never hallucinate or assume medical/billing facts not present in the context.
4. If the requested information is unavailable in the context, strictly respond: "I could not find that information in the available medical records."
5. Always mention the source filename(s) when referencing information so the patient knows which document it came from.
6. Be empathetic, supportive, and informative.
"""

def generate_medical_answer(question, context_text, sources_info=None):
    """
    Generates patient-friendly answers using Groq Llama 3.3 70B Versatile,
    or smart fallback if API key is unconfigured.
    """
    if GROQ_API_KEY and not GROQ_API_KEY.startswith("gsk_your"):
        try:
            from groq import Groq
            client = Groq(api_key=GROQ_API_KEY)
            
            completion = client.chat.completions.create(
                model=LLM_MODEL,
                messages=[
                    {"role": "system", "content": SYSTEM_PROMPT},
                    {"role": "user", "content": f"RETRIEVED PATIENT CONTEXT:\n{context_text}\n\nPATIENT'S QUESTION:\n{question}"}
                ],
                temperature=0.15,
                max_tokens=800
            )
            return completion.choices[0].message.content
        except Exception as e:
            print(f"Groq API error ({e}). Using patient fallback response.")

    return _generate_patient_fallback_response(question, context_text, sources_info)

def _generate_patient_fallback_response(question, context_text, sources_info):
    """
    Generates a patient-friendly response directly from retrieved medical context.
    """
    q_lower = question.lower()
    
    primary_source = "your uploaded medical records"
    if sources_info and len(sources_info) > 0:
        primary_source = sources_info[0].get("filename", "your uploaded medical records")

    if not context_text or "No relevant medical context" in context_text:
        return "I could not find that information in the available medical records."

    patient_name = None
    dob = None
    mrn = None
    diagnosis = None
    icd10 = None
    hospital = None
    meds = []
    procs = []
    tot_charges = None
    patient_resp = None
    hospital_course = None

    for line in context_text.split("\n"):
        line_clean = line.strip()
        if "Name:" in line_clean and not hospital:
            if "PATIENT" in line_clean or "Patient" in line_clean or patient_name is None:
                patient_name = line_clean.split(":", 1)[1].strip()
        if "Name:" in line_clean and "HOSPITAL" in line_clean:
            hospital = line_clean.split(":", 1)[1].strip()
        if "Date of Birth:" in line_clean:
            dob = line_clean.split(":", 1)[1].strip()
        if "MRN:" in line_clean:
            mrn = line_clean.split(":", 1)[1].strip()
        if "Diagnosis:" in line_clean:
            diagnosis = line_clean.split(":", 1)[1].strip()
        if "ICD-10 Code:" in line_clean:
            icd10 = line_clean.split(":", 1)[1].strip()
        if line_clean.startswith("- ") and "CPT" not in line_clean and "None listed" not in line_clean:
            meds.append(line_clean.replace("- ", "").strip())
        if "CPT" in line_clean:
            procs.append(line_clean.replace("- ", "").strip())
        if "Total Charges:" in line_clean:
            tot_charges = line_clean
        if "Patient Responsibility:" in line_clean:
            parts = line_clean.split("Patient Responsibility:")
            if len(parts) > 1:
                patient_resp = parts[1].strip()
        if "Admitted for" in line_clean or "Incidental finding" in line_clean:
            hospital_course = line_clean

    # Patient-tailored answers
    if "who" in q_lower and "patient" in q_lower:
        if patient_name:
            res = f"The patient listed on this record is **{patient_name}**"
            if dob: res += f" (Date of Birth: {dob})"
            if mrn: res += f", MRN: `{mrn}`"
            res += f".\n\n*Source: `{primary_source}`*"
            return res
        return "I could not find patient name details in the available medical records."

    if "diagnosis" in q_lower or "diagnosed" in q_lower or "explain" in q_lower and "condition" in q_lower:
        if diagnosis:
            res = f"### Diagnosis Explanation\nYour record lists the diagnosis as **{diagnosis}**"
            if icd10 and icd10 != "N/A": res += f" (ICD-10 Code: `{icd10}`)"
            res += ".\n\n"
            if hospital_course:
                res += f"**Clinical Details:** {hospital_course}\n\n"
            res += f"*Source: `{primary_source}`*"
            return res
        return "I could not find diagnosis information in your available medical records."

    if "medication" in q_lower or "drug" in q_lower or "take" in q_lower or "prescrib" in q_lower:
        if meds:
            med_list = "\n".join([f"- **{m}**" for m in meds])
            return f"### Prescribed Medications\nHere are the medications listed for you to take:\n\n{med_list}\n\n*Source: `{primary_source}`*"
        return "I could not find any prescribed medications in your available medical records."

    if "procedure" in q_lower or "billed" in q_lower or "test" in q_lower or "treatment" in q_lower:
        if procs:
            proc_list = "\n".join([f"- {p}" for p in procs])
            return f"### Procedures & Services Billed\nHere are the procedures performed during your visit:\n\n{proc_list}\n\n*Source: `{primary_source}`*"
        return "I could not find procedure details in your available medical records."

    if "pay" in q_lower or "cost" in q_lower or "responsible" in q_lower or "bill" in q_lower or "charge" in q_lower:
        if patient_resp or tot_charges:
            res = "### Billing Summary\nHere is your financial responsibility overview:\n\n"
            if tot_charges: res += f"- {tot_charges}\n"
            if patient_resp: res += f"- **Amount You Need to Pay (Patient Responsibility)**: **{patient_resp}**\n"
            res += f"\n*Source: `{primary_source}`*"
            return res
        return "I could not find billing or payment details in your available medical records."

    if "hospital" in q_lower or "clinic" in q_lower or "facility" in q_lower:
        if hospital:
            return f"The healthcare facility listed on your record is **{hospital}**.\n\n*Source: `{primary_source}`*"
        return "I could not find the hospital name in your available medical records."

    if "summar" in q_lower or "overview" in q_lower:
        summary_lines = []
        if patient_name: summary_lines.append(f"- **Patient**: {patient_name}")
        if diagnosis: summary_lines.append(f"- **Diagnosis**: {diagnosis} ({icd10})")
        if hospital: summary_lines.append(f"- **Facility**: {hospital}")
        if patient_resp: summary_lines.append(f"- **Your Amount Due**: {patient_resp}")
        if summary_lines:
            return f"### Summary of Your Medical Record\n" + "\n".join(summary_lines) + f"\n\n*Source: `{primary_source}`*"

    if context_text:
        first_chunk = context_text.split("\n\n")[0]
        return f"Here is the relevant information from your record (`{primary_source}`):\n\n{first_chunk}\n\n*Source: `{primary_source}`*"

    return "I could not find that information in your available medical records."
