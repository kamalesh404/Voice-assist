import re
from typing import Dict, Any, List


class NLPProcessor:
    """Handles parsing and intent extraction using local keyword matching (Free Fallback)."""

    APP_ALIASES = {
        "vscode": "code",
        "vs code": "code",
        "terminal": "wt",
        "notepad": "notepad",
        "calculator": "calc",
    }

    def __init__(self):
        pass

    def extract_intent(self, text: str, context: List[Dict[str, str]]) -> Dict[str, Any]:
        """Uses keyword and regex matching to parse natural language into a structured JSON intent."""
        raw = text.strip()
        lowered = raw.lower()

        # Check for browser intent
        if "open" in lowered and ("browser" in lowered or "chrome" in lowered or "firefox" in lowered or "website" in lowered):
            url = "https://google.com"
            if "youtube" in lowered:
                url = "https://youtube.com"
            elif "github" in lowered:
                url = "https://github.com"
            return {"action": "system_op", "parameters": {"task": "open_browser", "url": url}}

        # Check for desktop app launch intent
        if lowered.startswith("launch ") or lowered.startswith("open "):
            for alias, binary in self.APP_ALIASES.items():
                if alias in lowered:
                    return {"action": "system_op", "parameters": {"task": "launch_app", "app": binary}}

        # Check for volume control intent
        vol_match = re.search(r"volume\s+(up|down|mute|unmute|\d{1,3})", lowered)
        if vol_match:
            level = vol_match.group(1)
            return {"action": "system_op", "parameters": {"task": "set_volume", "value": level}}

        # Check for countdown timer intent
        timer_match = re.search(r"timer\s+(?:for\s+)?(\d+)\s*(seconds?|secs?|minutes?|mins?)", lowered)
        if timer_match:
            amount = int(timer_match.group(1))
            unit = timer_match.group(2)
            seconds = amount * 60 if unit.startswith("min") else amount
            return {"action": "system_op", "parameters": {"task": "set_timer", "seconds": seconds}}

        # Check for stats intent
        if any(k in lowered for k in ("cpu", "ram", "memory", "stats", "status")):
            return {"action": "system_op", "parameters": {"task": "get_stats"}}

        # Check for time intent
        if "time" in lowered:
            return {"action": "system_op", "parameters": {"task": "get_time"}}

        return {"action": "unknown", "error": "No matching intent found."}

    def extract_intent_with_confidence(self, text: str, context: List[Dict[str, str]]) -> Dict[str, Any]:
        """Return parsed intent alongside confidence score and contextual follow-up hint."""
        intent = self.extract_intent(text, context)
        if intent.get("action") != "unknown":
            return {**intent, "confidence": 0.92}

        lowered = text.lower().strip()
        if ("again" in lowered or "repeat" in lowered) and context:
            for prev in reversed(context):
                if prev.get("role") == "user":
                    prior = self.extract_intent(prev.get("content", ""), [])
                    if prior.get("action") != "unknown":
                        return {**prior, "confidence": 0.78, "replayed": True}

        return {**intent, "confidence": 0.0}
