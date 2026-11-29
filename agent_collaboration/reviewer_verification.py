
class Reviewer:
    def __init__(self):
        self.review_records = []

    # Review an agent's claim and evidence
    def review_claim(self, agent_name, claim, evidence=None):
        evidence = evidence or []

        if evidence:
            status = "needs_verification"
            feedback = "Evidence provided. Its relevance and reliability must be checked."
        else:
            status = "unverified"
            feedback = "Supporting evidence is missing. Please provide evidence."

        review = {
            "agent_name": agent_name,
            "claim": claim,
            "evidence": evidence,
            "status": status,
            "feedback": feedback,
            "correction_rounds": 0
        }

        self.review_records.append(review)
        return review

    # Request a correction, allowing at most two rounds
    def request_correction(self, review):
        if review["correction_rounds"] < 2:
            review["correction_rounds"] += 1
            review["status"] = "correction_requested"
            review["feedback"] = (
                "Please correct the claim or provide better evidence."
            )
            return "Correction requested from the agent."

        review["status"] = "unverified"
        review["feedback"] = (
            "Maximum correction rounds reached. Claim remains unverified."
        )
        return "Maximum correction rounds reached."

    # Record the agent's corrected claim and evidence
    def submit_correction(self, review, corrected_claim, evidence):
        if review["correction_rounds"] == 0:
            return "No correction has been requested."

        if review["correction_rounds"] > 2:
            return "Maximum correction rounds reached."

        review["claim"] = corrected_claim
        review["evidence"] = evidence or []
        review["status"] = "needs_verification"
        review["feedback"] = (
            "Correction received. The reviewer must check it again."
        )

        return review

    # Mark a claim after actual review
    def finalize_review(self, review, is_supported):
        if is_supported:
            if review["correction_rounds"] > 0:
                review["status"] = "corrected"
            else:
                review["status"] = "verified"

            review["feedback"] = "Claim is supported by the reviewed evidence."
        else:
            review["status"] = "unverified"
            review["feedback"] = "Claim is not sufficiently supported."

        return review

    # Get all review records
    def get_reviews(self):
        return self.review_records
