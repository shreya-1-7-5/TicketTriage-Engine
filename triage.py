import pandas as pd
from utils import *
from retriever import Retriever

retriever = Retriever("corpus")

DEBUG = False


# ---------------- PROCESS ROW ----------------
def process_row(issue, subject, company):
    combined = f"{subject} {issue}"
    text = preprocess(combined)

    # 🔹 Multi-intent (basic handling)
    if " and " in text:
        text = text.split(" and ")[0]

    request_type = classify_request(text)
    product_area = classify_product(text, company)
    risk = assess_risk(text)

    docs = retriever.search(text)
    docs_found = len(docs) > 0

    # 🔹 Confidence
    confidence = 0.9 if docs_found else 0.5

    if DEBUG:
        print("TEXT:", text)
        print("RISK:", risk, "DOCS:", docs_found)

    # ---------------- INVALID ----------------
    if request_type == "invalid":
        return [
            issue, subject, company,
            "This request is outside the supported scope.",
            product_area, "replied", request_type,
            "Marked as invalid or malicious request.",
            confidence
        ]

    # ---------------- DECISION ----------------
    if should_escalate(risk, text, docs_found):
        status = "escalated"

        if "access" in text:
            response = (
                "Hi,\n\n"
                "Access to a workspace is controlled by the workspace admin. "
                "Please contact your admin to restore access. "
                "Support cannot grant access without authorization."
            )

        elif any(k in text for k in ["payment", "transaction", "charged"]):
            response = (
                "Hi,\n\n"
                "For payment-related concerns, please contact your card issuer immediately. "
                "They can investigate and resolve the issue securely."
            )

        else:
            response = (
                "Hi,\n\n"
                "This issue requires further assistance from support. "
                "Please contact the appropriate support team."
            )

    else:
        status = "replied"
        response = generate_response(docs)

    # ---------------- JUSTIFICATION ----------------
    if request_type == "invalid":
        justification = "Invalid or malicious request detected."

    elif any(k in text for k in ["lost access", "not admin"]):
        justification = "Escalated due to access control requiring admin permissions."

    elif risk == "high":
        justification = "Escalated due to high-risk indicators (security/financial concern)."

    elif not docs_found:
        justification = "Escalated due to lack of relevant support documentation."

    else:
        justification = "Replied using retrieved support documentation with low risk."

    return [
        issue,
        subject,
        company,
        response,
        product_area,
        status,
        request_type,
        justification,
        confidence
    ]


# ---------------- MAIN ----------------
def main():
    print("🚀 Starting triage system...")

    df = pd.read_csv("support_tickets.csv")
    df.columns = df.columns.str.strip().str.lower()

    outputs = []

    for _, row in df.iterrows():
        outputs.append(
            process_row(
                str(row.get("issue", "")),
                str(row.get("subject", "")),
                str(row.get("company", ""))
            )
        )

    # ✅ Final Output Format
    out_df = pd.DataFrame(outputs, columns=[
        "Issue", "Subject", "Company", "Response",
        "Product Area", "Status", "Request Type", "Justification",
        "Confidence"
    ])

    out_df.to_csv("output.csv", index=False)

    print("✅ output.csv generated successfully")


# ---------------- ENTRY ----------------
if __name__ == "__main__":
    main()