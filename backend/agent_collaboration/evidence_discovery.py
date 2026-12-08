
import os
import re
from urllib.parse import urlparse

from dotenv import load_dotenv
from openai import OpenAI
from ddgs import DDGS


# Load environment variables from the project's .env file.
load_dotenv()


class EvidenceDiscoveryAgent:

    def __init__(self):

        self.api_key = os.getenv("GROQ_API_KEY")

        self.model = os.getenv(
            "GROQ_MODEL",
            "openai/gpt-oss-120b"
        )

        # Groq is optional. DDGS can work without a Groq API key.
        self.client = None

        if self.api_key:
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

        print("\n========== EVIDENCE DISCOVERY ==========")
        print("Agent:", agent_name)
        print("Claim:", claim)

        groq_error = None
        ddgs_error = None

        # ----------------------------------------------
        # PRIMARY: GROQ BROWSER SEARCH
        # ----------------------------------------------

        if self.client:

            print("Trying primary provider: Groq")
            print("Model:", self.model)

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
8. Return exact HTTPS URLs of sources found during browsing.
9. If no relevant sources are found, say so clearly.

Return your answer using this structure:

RESEARCH SUMMARY:
A concise summary of findings.

SOURCES:
1. Title:
   URL:
   Relevance:

LIMITATIONS:
Mention information that could not be verified.
"""

            try:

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

                if sources:

                    result = {
                        "agent_name": agent_name,
                        "claim": claim,
                        "status": "sources_found",
                        "provider": "groq",
                        "fallback_used": False,
                        "sources": sources,
                        "discovery_summary": feedback
                    }

                    self.discovery_records.append(result)
                    self.display_result(result)

                    return result

                print(
                    "Groq returned no usable URLs. "
                    "Trying DDGS fallback."
                )

            except Exception as error:

                groq_error = str(error)

                print(
                    "Groq discovery failed:",
                    groq_error
                )

        else:

            groq_error = (
                "GROQ_API_KEY is unavailable. "
                "Primary discovery was skipped."
            )

            print(groq_error)

        # ----------------------------------------------
        # FALLBACK: DDGS WEB SEARCH
        # ----------------------------------------------

        print("\nTrying fallback provider: DDGS")

        try:

            search_results = DDGS().text(
                claim.strip()[:500],
                max_results=5
            )

            sources = []
            seen_urls = set()

            for item in search_results or []:

                if not isinstance(item, dict):
                    continue

                url = item.get("href", "")

                if not self.is_usable_url(url):
                    continue

                normalized_url = url.rstrip("/")

                if normalized_url in seen_urls:
                    continue

                seen_urls.add(normalized_url)

                sources.append({
                    "title": (
                        item.get("title")
                        or "Source discovered by DDGS"
                    ),
                    "url": url,
                    "search_snippet": (
                        item.get("body") or ""
                    )
                })

            summary = (
                "Groq discovery was unavailable or returned "
                "no usable URLs. DDGS fallback search was used. "
                "Search snippets are discovery information only; "
                "the Evidence Verifier must retrieve and assess "
                "the actual webpage content."
            )

            if groq_error:
                summary += (
                    "\nGroq issue: " + groq_error
                )

            result = {
                "agent_name": agent_name,
                "claim": claim,
                "status": (
                    "sources_found"
                    if sources
                    else "no_sources_found"
                ),
                "provider": "ddgs",
                "fallback_used": True,
                "sources": sources,
                "discovery_summary": summary
            }

            if not sources:
                result["error"] = (
                    "DDGS search completed but returned "
                    "no usable HTTPS webpage URLs."
                )

            self.discovery_records.append(result)
            self.display_result(result)

            return result

        except Exception as error:

            ddgs_error = str(error)

            print(
                "DDGS fallback failed:",
                ddgs_error
            )

            result = {
                "agent_name": agent_name,
                "claim": claim,
                "status": "discovery_failed",
                "provider": None,
                "fallback_used": True,
                "sources": [],
                "discovery_summary": None,
                "error": (
                    "All discovery methods failed. "
                    "Groq: "
                    + str(groq_error)
                    + " | DDGS: "
                    + ddgs_error
                )
            }

            self.discovery_records.append(result)
            self.display_result(result)

            return result

    # --------------------------------------------------
    # 2. VALIDATE DISCOVERED URL CANDIDATES
    # --------------------------------------------------

    def is_usable_url(self, url):

        if not isinstance(url, str):
            return False

        try:

            parsed = urlparse(url.strip())

            if parsed.scheme.lower() != "https":
                return False

            if not parsed.hostname:
                return False

            if parsed.username or parsed.password:
                return False

            hostname = parsed.hostname.lower()

            if (
                hostname.endswith(".pdf")
                or hostname.endswith("google.com")
                or hostname.endswith("bing.com")
                or hostname.endswith("duckduckgo.com")
            ):
                return False

            # The current Evidence Verifier supports HTML,
            # not PDF documents.
            if parsed.path.lower().endswith(".pdf"):
                return False

            return True

        except (ValueError, AttributeError):
            return False

    # --------------------------------------------------
    # 3. EXTRACT SOURCE URLS FROM TEXT
    # --------------------------------------------------

    def extract_sources(self, response_text):

        sources = []
        seen_urls = set()

        if not isinstance(response_text, str):
            return sources

        urls = re.findall(
            r'https://[^\s<>"\]\)]+',
            response_text
        )

        for url in urls:

            url = url.rstrip(".,;:!?")

            if not self.is_usable_url(url):
                continue

            normalized_url = url.rstrip("/")

            if normalized_url in seen_urls:
                continue

            seen_urls.add(normalized_url)

            sources.append({
                "title": "Source discovered from existing findings",
                "url": url
            })

        return sources

    # --------------------------------------------------
    # 4. DISPLAY DISCOVERY RESULTS
    # --------------------------------------------------

    def display_result(self, result):

        print("\n--- DISCOVERY RESULT ---")

        print("Status:", result["status"])
        print("Provider:", result.get("provider"))
        print(
            "Fallback used:",
            result.get("fallback_used")
        )

        print(
            "Sources found:",
            len(result["sources"])
        )

        print("\nResearch Summary:")

        print(
            result.get("discovery_summary")
        )

        if result.get("error"):
            print("\nError:", result["error"])

        print("\nDiscovered Sources:")

        if not result["sources"]:

            print("No usable source URLs found.")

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

                if source.get("search_snippet"):
                    print(
                        "Search snippet:",
                        source["search_snippet"]
                    )

        print(
            "\n========================================"
        )

    # --------------------------------------------------
    # 5. RETURN ALL DISCOVERY RECORDS
    # --------------------------------------------------

    def get_records(self):

        return self.discovery_records
