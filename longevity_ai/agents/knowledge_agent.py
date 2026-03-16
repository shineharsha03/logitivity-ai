"""
Agent 4 — Medical Knowledge Retrieval Agent

Retrieves evidence-based research from PubMed related to detected aging drivers.
"""

import urllib.parse
import urllib.request
import json
from typing import Any


class KnowledgeRetrievalAgent:
    """Fetches relevant medical literature from PubMed."""

    PUBMED_BASE = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/"

    def _search_pubmed(self, query: str, max_results: int = 3) -> list[dict[str, Any]]:
        """Search PubMed and return article summaries."""
        try:
            encoded = urllib.parse.quote(query)
            url = f"{self.PUBMED_BASE}esearch.fcgi?db=pubmed&term={encoded}&retmax={max_results}&retmode=json"
            with urllib.request.urlopen(url, timeout=10) as resp:
                data = json.loads(resp.read().decode())
            id_list = data.get("esearchresult", {}).get("idlist", [])
            if not id_list:
                return []

            ids = ",".join(id_list)
            fetch_url = f"{self.PUBMED_BASE}esummary.fcgi?db=pubmed&id={ids}&retmode=json"
            with urllib.request.urlopen(fetch_url, timeout=10) as resp:
                summary_data = json.loads(resp.read().decode())

            articles = []
            for uid in id_list:
                doc = summary_data.get("result", {}).get(uid, {})
                title = doc.get("title", "N/A")
                pubdate = doc.get("pubdate", "N/A")
                year = pubdate[:4] if pubdate and len(pubdate) >= 4 else "N/A"
                articles.append({
                    "title": title,
                    "publication_year": year,
                    "pmid": uid,
                })
            return articles
        except Exception:
            return []

    def analyze(self, drivers: list[str]) -> list[dict[str, Any]]:
        """
        Build search queries from drivers and retrieve relevant articles.

        Returns list of {title, abstract_summary, publication_year}.
        """
        query_templates = [
            ("visceral fat", "visceral fat cardiovascular aging"),
            ("obesity", "obesity metabolic syndrome aging"),
            ("waist", "waist circumference metabolic syndrome"),
            ("cardiovascular", "cardiovascular aging blood pressure"),
            ("pulse", "resting heart rate cardiovascular risk"),
        ]

        seen_titles: set[str] = set()
        results: list[dict[str, Any]] = []

        driver_text = " ".join(drivers).lower() if drivers else ""
        for driver_lower, query in query_templates:
            if any(d in driver_text for d in driver_lower.split()):
                for art in self._search_pubmed(query, max_results=2):
                    if art["title"] not in seen_titles:
                        seen_titles.add(art["title"])
                        art["abstract_summary"] = f"PubMed PMID: {art.get('pmid', 'N/A')}"
                        results.append(art)
                if len(results) >= 5:
                    break

        if not results:
            # Fallback generic search
            for art in self._search_pubmed("biological aging biomarkers intervention", max_results=3):
                results.append(art)

        return results[:6]
