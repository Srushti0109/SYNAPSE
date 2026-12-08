
import os

from dotenv import load_dotenv
from openai import OpenAI


# Load environment variables from the project's .env file
load_dotenv()


class EvidenceDiscoveryAgent:

    def __init__(self):

        self.api_key = os.getenv("GROQ_API_KEY")

        self.model = os.getenv(
            "GROQ_MODEL",
            "openai/gpt-oss-120b"
        )

        if not self.api_key:
            raise ValueError(
                "GROQ_API_KEY not found in .env file."
            )

        # Groq uses an OpenAI-compatible API.
        self.client = OpenAI(
            api_key=self.api_key,
            base_url="https://api.groq.com/openai/v1"
        )

        self.discovery_records = []

    # --------------------------------------------------
    # 1. DISCOVER SOURCES FOR A CLAIM
    # --------------------------------------------------

    def discover_sources(
        self,
        claim,
        agent_name="Unknown Agent"
    ):

        if not isinstance(claim, str) or not claim.strip():
            raise ValueError(
                "Claim must be a non-empty string."
            )

        prompt = f"""
You are the Evidence Discovery Agent in SYNAPSE.

Your task is to discover real and relevant online sources
that may provide evidence for a factual claim.

CLAIM:
{claim}

INSTRUCTIONS:

1. You MUST use browser search to search the internet.
2. Prefer authoritative sources:
   - Government websites
   - Universities
   - Research institutions
   - Official organizations
   - Peer-reviewed research
3. Find sources directly related to the claim.
4. Do not invent URLs, titles or publications.
5. Do not assume that a source supports the claim.
6. Include contradictory evidence when relevant.
7. Explain briefly why each source is relevant.
8. Return the exact HTTPS URLs of sources found during browsing.
9. If no relevant sources are found, say so clearly.

Return your answer using this structure:

RESEARCH SUMMARY:
A concise summary of findings.

SOURCES:
1. Title:
   URL:
   Relevance:

2. Title:
   URL:
   Relevance:

LIMITATIONS:
Mention information that could not be verified.
"""

        print("\n========== EVIDENCE DISCOVERY ==========")
        print("Agent:", agent_name)
        print("Claim:", claim)
        print("Provider: Groq")
        print("Model:", self.model)

        try:

            # Use Groq's built-in browser search.
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {
                        "role": "user",
                        "content": prompt
                    }
                ],
                tools=[
                    {
                        "type": "browser_search"
                    }
                ],
                tool_choice="required",
                temperature=1,
                max_completion_tokens=4096,
                stream=False
            )

            feedback = (
                response.choices[0].message.content
            )

            if not feedback:
                raise RuntimeError(
                    "Groq returned an empty response."
                )

            sources = self.extract_sources(feedback)

            result = {
                "agent_name": agent_name,
                "claim": claim,
                "status": (
                    "sources_found"
                    if sources
                    else "no_sources_found"
                ),
                "sources": sources,
                "discovery_summary": feedback
            }

            self.discovery_records.append(result)

            self.display_result(result)

            return result

        except Exception as error:

            print(
                "\nEvidence Discovery failed:",
                str(error)
            )

            result = {
                "agent_name": agent_name,
                "claim": claim,
                "status": "discovery_failed",
                "sources": [],
                "discovery_summary": None,
                "error": str(error)
            }

            self.discovery_records.append(result)

            return result

    # --------------------------------------------------
    # 2. EXTRACT SOURCE URLS FROM GROQ RESPONSE
    # --------------------------------------------------

    def extract_sources(self, response_text):

        sources = []
        seen_urls = set()

        if not isinstance(response_text, str):
            return sources

        # Extract HTTPS URLs from the browser-search response.
        import re

        urls = re.findall(
            r'https://[^\s<>"\]\)]+',
            response_text
        )

        for url in urls:

            # Remove common trailing punctuation.
            url = url.rstrip(".,;:!?")

            if "google.com/search" in url.lower():
                continue

            if url in seen_urls:
                continue

            seen_urls.add(url)

            sources.append({
                "title": "Source discovered by Groq Browser Search",
                "url": url
            })

        return sources

    # --------------------------------------------------
    # 3. DISPLAY DISCOVERY RESULTS
    # --------------------------------------------------

    def display_result(self, result):

        print("\n--- DISCOVERY RESULT ---")

        print("Status:", result["status"])

        print(
            "Sources found:",
            len(result["sources"])
        )

        print("\nResearch Summary:")

        print(
            result["discovery_summary"]
        )

        print("\nDiscovered Sources:")

        if not result["sources"]:

            print("No source URLs found.")

        else:

            for index, source in enumerate(
                result["sources"],
                start=1
            ):

                print(f"\nSource {index}")

                print(
                    "Title:",
                    source["title"]
                )

                print(
                    "URL:",
                    source["url"]
                )

        print(
            "\n========================================"
        )

    # --------------------------------------------------
    # 4. RETURN ALL DISCOVERY RECORDS
    # --------------------------------------------------

    def get_records(self):

        return self.discovery_records
