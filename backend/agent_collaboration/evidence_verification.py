
import ipaddress
import re
import socket
from urllib.parse import urlparse, urljoin

import requests
from bs4 import BeautifulSoup

from agent_collaboration.agent_executor import AgentExecutor


class EvidenceVerifier:

    def __init__(self):
        self.evidence_records = []
        self.executor = AgentExecutor()

    # 1. Validate HTTPS URLs and block private or local addresses
    def validate_url(self, url):

        if not isinstance(url, str):
            return False

        try:
            parsed = urlparse(url.strip())

            if parsed.scheme != "https":
                return False

            if not parsed.hostname:
                return False

            if parsed.username or parsed.password:
                return False

            addresses = socket.getaddrinfo(
                parsed.hostname,
                443,
                type=socket.SOCK_STREAM
            )

            for address in addresses:
                ip = ipaddress.ip_address(address[4][0])

                if not ip.is_global:
                    return False

            return True

        except (ValueError, OSError, socket.gaierror):
            return False

    # 2. Retrieve text from a public webpage
    # Redirect destinations are validated before following them.
    def retrieve_source(self, url):

        current_url = url

        for attempt in range(4):

            if not self.validate_url(current_url):
                return {
                    "status": "invalid_url",
                    "message": "URL or redirect destination is invalid or non-public.",
                    "title": None,
                    "content": None
                }

            try:
                response = requests.get(
                    current_url,
                    timeout=15,
                    allow_redirects=False,
                    headers={
                        "User-Agent": "SYNAPSE-EvidenceChecker/1.0"
                    },
                    stream=True
                )

                if response.status_code in (301, 302, 303, 307, 308):

                    location = response.headers.get("Location")
                    response.close()

                    if not location:
                        return {
                            "status": "retrieval_failed",
                            "message": "Redirect destination not provided.",
                            "title": None,
                            "content": None
                        }

                    if attempt == 3:
                        return {
                            "status": "retrieval_failed",
                            "message": "Too many redirects.",
                            "title": None,
                            "content": None
                        }

                    current_url = urljoin(current_url, location)
                    continue

                try:
                    if response.status_code != 200:
                        return {
                            "status": "retrieval_failed",
                            "message": f"HTTP status: {response.status_code}",
                            "title": None,
                            "content": None
                        }

                    content_type = response.headers.get(
                        "Content-Type", ""
                    ).lower()

                    if "text/html" not in content_type:
                        return {
                            "status": "unsupported_content",
                            "message": "The URL did not return an HTML webpage.",
                            "title": None,
                            "content": None
                        }

                    downloaded = bytearray()

                    for chunk in response.iter_content(8192):

                        downloaded.extend(chunk)

                        if len(downloaded) > 1_000_000:
                            return {
                                "status": "source_too_large",
                                "message": "Webpage exceeded the 1 MB limit.",
                                "title": None,
                                "content": None
                            }

                    soup = BeautifulSoup(
                        bytes(downloaded),
                        "html.parser"
                    )

                    for element in soup(
                        ["script", "style", "nav", "footer", "header"]
                    ):
                        element.decompose()

                    title = (
                        soup.title.get_text(strip=True)
                        if soup.title
                        else "Untitled webpage"
                    )

                    content = soup.get_text(
                        separator=" ",
                        strip=True
                    )

                    if not content:
                        return {
                            "status": "empty_source",
                            "message": "No readable webpage text was found.",
                            "title": title,
                            "content": None
                        }

                    return {
                        "status": "retrieved",
                        "message": "Webpage content retrieved successfully.",
                        "title": title,
                        "content": content[:5000]
                    }

                finally:
                    response.close()

            except requests.RequestException as error:

                return {
                    "status": "retrieval_failed",
                    "message": str(error),
                    "title": None,
                    "content": None
                }

        return {
            "status": "retrieval_failed",
            "message": "Unable to retrieve source.",
            "title": None,
            "content": None
        }

    # 3. Extract a field from the model's text response
    # Supports same-line headings and Markdown formatting.
    def extract_section(self, response_text, heading):

        if not isinstance(response_text, str):
            return "Not provided."

        pattern = (
            rf"(?ims)^\s*(?:\*\*|__)?"
            rf"{re.escape(heading)}"
            rf"(?:\*\*|__)?\s*:?\s*"
            rf"(.*?)(?=^\s*(?:\*\*|__)?"
            rf"(?:STATUS|EXPLANATION|SUPPORTING EXCERPT|LIMITATIONS)"
            rf"(?:\*\*|__)?\s*:|\Z)"
        )

        match = re.search(pattern, response_text)

        if match:
            return match.group(1).strip()

        return "Not provided."

    # 4. Assess whether retrieved evidence supports a claim
    def assess_claim(self, claim, evidence_results):

        retrieved_sources = [
            item for item in evidence_results
            if item.get("status") == "retrieved"
        ]

        if not retrieved_sources:
            return {
                "status": "inconclusive",
                "explanation": "No source content was successfully retrieved.",
                "supporting_excerpt": "Not available.",
                "limitations": "There is no retrieved evidence to assess.",
                "model_response": None
            }

        source_information = ""

        for index, source in enumerate(retrieved_sources, start=1):

            source_information += f"""
SOURCE {index}
Title: {source.get('title')}
URL: {source.get('url')}
Content:
{source.get('content')}
"""

        prompt = f"""
You are the Evidence Assessment Agent in SYNAPSE.

Assess the claim using ONLY the retrieved source content.

CLAIM:
{claim}

RETRIEVED SOURCES:
{source_information}

Choose exactly one status:
supported
contradicted
inconclusive
unrelated

Rules:
1. Do not use outside knowledge.
2. Do not invent facts or sources.
3. A source being accessible does not mean it supports the claim.
4. If the source only partially supports the claim, explain the limitation.
5. If evidence is insufficient, choose inconclusive.
6. Explain which source content supports or contradicts the claim.
7. Include a short exact excerpt from the retrieved source when possible.
8. Do not mark a claim supported unless the retrieved text directly supports it.

Return your response using exactly these headings:

STATUS: supported / contradicted / inconclusive / unrelated

EXPLANATION:
Your explanation.

SUPPORTING EXCERPT:
The exact relevant source excerpt, or Not available.

LIMITATIONS:
Any limitations.
"""

        try:
            # Use Groq instead of Gemini for evidence assessment.
            feedback = self.executor.execute(
                agent_name="Evidence Assessment Agent",
                role="Evidence Assessment Specialist",
                task=prompt,
                provider="gemini"
            )

            # Diagnostic output: inspect the model's actual response.
            print(
                "\n========== GEMINI RAW EVIDENCE RESPONSE =========="
            )
            print(repr(feedback))
            print(
                "================================================\n"
            )

            raw_status = self.extract_section(
                feedback,
                "STATUS"
            ).strip().lower()

            # Accept a status only if it is exactly one allowed value.
            allowed_statuses = {
                "supported",
                "contradicted",
                "inconclusive",
                "unrelated"
            }

            # Also handle responses such as "STATUS: supported - ..."
            status_match = re.match(
                r"^(supported|contradicted|inconclusive|unrelated)\b",
                raw_status
            )

            if status_match:
                assessment_status = status_match.group(1)
            else:
                assessment_status = "inconclusive"

            explanation = self.extract_section(
                feedback,
                "EXPLANATION"
            )

            supporting_excerpt = self.extract_section(
                feedback,
                "SUPPORTING EXCERPT"
            )

            limitations = self.extract_section(
                feedback,
                "LIMITATIONS"
            )

            if assessment_status not in allowed_statuses:
                assessment_status = "inconclusive"

            return {
                "status": assessment_status,
                "explanation": explanation,
                "supporting_excerpt": supporting_excerpt,
                "limitations": limitations,
                "model_response": feedback
            }

        except Exception as error:

            return {
                "status": "assessment_failed",
                "explanation": "The model could not assess the evidence.",
                "supporting_excerpt": "Not available.",
                "limitations": str(error),
                "model_response": None
            }

    # 5. Check evidence submitted by an agent
    def verify_evidence(self, agent_name, claim, evidence):

        results = []

        if not evidence:

            result = {
                "agent_name": agent_name,
                "claim": claim,
                "status": "unverified",
                "message": "No supporting evidence was provided.",
                "evidence": [],
                "claim_assessment": {
                    "status": "inconclusive",
                    "explanation": "No evidence was provided.",
                    "supporting_excerpt": "Not available.",
                    "limitations": "There is no source content to assess.",
                    "model_response": None
                }
            }

            self.evidence_records.append(result)
            return result

        for item in evidence:

            if isinstance(item, str):
                url = item

            elif isinstance(item, dict):
                url = item.get("url", "")

            else:
                url = ""

            source = self.retrieve_source(url)

            results.append({
                "url": url,
                "status": source["status"],
                "message": source["message"],
                "title": source["title"],
                "content": source["content"]
            })

            print("\n--- SOURCE RETRIEVAL ---")
            print("URL:", url)
            print("Status:", source["status"])
            print("Message:", source["message"])
            print("Title:", source["title"])

        retrieved = any(
            item["status"] == "retrieved"
            for item in results
        )

        result = {
            "agent_name": agent_name,
            "claim": claim,
            "status": "pending_claim_assessment",
            "message": "Evidence is awaiting assessment.",
            "evidence": results,
            "claim_assessment": None,
            "reviewer_status": "pending"
        }

        if retrieved:

            assessment = self.assess_claim(
                claim,
                results
            )

            result["claim_assessment"] = assessment

            if assessment["status"] in {
                "supported",
                "contradicted",
                "inconclusive",
                "unrelated"
            }:

                result["status"] = "assessment_completed"

                result["message"] = (
                    "The evidence assessment is complete. "
                    "The Reviewer Agent must examine the evidence "
                    "before deciding the final claim status."
                )

            else:

                result["status"] = "pending_claim_assessment"
                result["message"] = assessment["explanation"]

        else:

            result["status"] = "unverified"

            result["message"] = (
                "No evidence source could be retrieved successfully."
            )

        self.evidence_records.append(result)

        return result

    # 6. Return all evidence verification records
    def get_records(self):

        return self.evidence_records
