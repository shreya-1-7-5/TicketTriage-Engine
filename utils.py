import re

def preprocess(text):
    if not text:
        return ""
    text = text.lower()
    text = re.sub(r'\s+', ' ', text)
    return text.strip()



def classify_request(text):
    if any(k in text for k in ["feature request", "add feature"]):
        return "feature_request"
    if any(k in text for k in ["bug", "error", "crash", "not working"]):
        return "bug"
    if any(k in text for k in ["access", "login", "issue", "problem"]):
        return "product_issue"
    return "invalid"



def classify_product(text, company):
    if company and company.lower() != "none":
        return company

    if "claude" in text:
        return "Claude"
    if any(k in text for k in ["assessment", "test", "submission"]):
        return "HackerRank"
    if any(k in text for k in ["card", "payment", "transaction"]):
        return "Visa"

    return "General"



def assess_risk(text):
    score = 0

    if any(k in text for k in ["lost access", "removed my access", "not admin", "permission denied"]):
        score += 4

    if any(k in text for k in ["fraud", "unauthorized", "charged", "payment issue"]):
        score += 3

    if any(k in text for k in ["error", "failed", "not working"]):
        score += 2

    if score >= 4:
        return "high"
    elif score >= 2:
        return "medium"
    return "low"



def should_escalate(risk, text, docs_found):
    if any(k in text for k in ["lost access", "restore access", "not admin"]):
        return True
    if risk == "high":
        return True
    if not docs_found:
        return True
    return False


def generate_response(docs):
    doc = docs[0]
    return (
        "Hi,\n\n"
        f"{doc[:300]}...\n\n"
        "If this does not resolve your issue, please contact support."
    )



def build_justification(risk, text, docs_found):
    if any(k in text for k in ["lost access", "not admin"]):
        return "Escalated because access restoration requires admin permissions."

    if risk == "high":
        return "Escalated due to high-risk issue (security/financial)."

    if not docs_found:
        return "Escalated due to no relevant support documentation found."

    return "Replied using relevant support documentation with acceptable risk."