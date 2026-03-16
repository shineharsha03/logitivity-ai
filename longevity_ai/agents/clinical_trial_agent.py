"""
Agent 7 — Clinical Trial Discovery Agent

Searches ClinicalTrials.gov for trials relevant to detected aging drivers.
"""

import urllib.parse
import urllib.request
import json
from typing import Any


class ClinicalTrialAgent:
    """Discovers relevant clinical trials from ClinicalTrials.gov."""

    API_BASE = "https://clinicaltrials.gov/api/v2/studies"

    def _search_trials(self, query: str, max_results: int = 3) -> list[dict[str, Any]]:
        """Search ClinicalTrials.gov API."""
        try:
            params = {
                "query.term": query,
                "format": "json",
                "countTotal": "true",
                "pageSize": max_results,
            }
            url = f"{self.API_BASE}?{urllib.parse.urlencode(params)}"
            with urllib.request.urlopen(url, timeout=15) as resp:
                data = json.loads(resp.read().decode())

            trials = []
            for study in data.get("studies", [])[:max_results]:
                protocol = study.get("protocolSection", {})
                ident = protocol.get("identificationModule", {})
                design = protocol.get("designModule", {})
                contacts = protocol.get("contactsLocationsModule", {})

                phases = design.get("phases", [])
                phase = phases[0] if phases else "N/A"

                locations = contacts.get("locations", [])
                loc_str = locations[0].get("city", "N/A") if locations else "N/A"

                eligibility = protocol.get("eligibilityModule", {})
                criteria = eligibility.get("eligibilityCriteria") or "N/A"
                summary = criteria[:200] + "..." if criteria and len(str(criteria)) > 200 else (criteria or "N/A")

                trials.append({
                    "title": ident.get("briefTitle", "N/A"),
                    "location": loc_str,
                    "phase": phase,
                    "eligibility_summary": summary,
                })
            return trials
        except Exception:
            return []

    def analyze(self, drivers: list[str]) -> list[dict[str, Any]]:
        """
        Build queries from drivers and return relevant trials.

        Returns list of {trial_title, location, trial_phase, eligibility_summary}.
        """
        query_map = [
            ("obesity", "obesity intervention trial"),
            ("visceral", "waist circumference metabolic trial"),
            ("cardiovascular", "cardiovascular risk reduction trial"),
            ("blood pressure", "hypertension lifestyle trial"),
            ("metabolic", "metabolic syndrome trial"),
        ]

        seen_titles: set[str] = set()
        results: list[dict[str, Any]] = []
        driver_text = " ".join(drivers).lower()

        for key, query in query_map:
            if key in driver_text:
                for trial in self._search_trials(query, max_results=2):
                    if trial["title"] not in seen_titles:
                        seen_titles.add(trial["title"])
                        results.append(trial)
                if len(results) >= 5:
                    break

        if not results:
            for trial in self._search_trials("longevity aging intervention", max_results=3):
                results.append(trial)

        return results[:5]
