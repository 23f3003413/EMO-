from dataclasses import dataclass, field
from typing import List, Dict, Optional
import re


@dataclass
class TripMemory:
    conversation_history: List[Dict[str, str]] = field(default_factory=list)
    current_destination: str = ""
    current_days: int = 0
    current_travelers: int = 1
    current_style: str = "moderate"
    last_places_json: str = ""
    last_budget_json: str = ""

    def add_user_message(self, content: str):
        self.conversation_history.append({"role": "user", "content": content})
        self._extract_preferences(content)

    def add_assistant_message(self, content: str):
        self.conversation_history.append({"role": "assistant", "content": content})

    def _extract_preferences(self, text: str):
        text_lower = text.lower()

        # Travel style detection
        if any(w in text_lower for w in ["cheap", "budget", "low cost", "affordable", "backpacker"]):
            self.current_style = "budget"
        elif any(w in text_lower for w in ["luxury", "premium", "5 star", "five star", "high end"]):
            self.current_style = "luxury"
        elif any(w in text_lower for w in ["moderate", "mid", "normal", "average"]):
            self.current_style = "moderate"

        # Days detection
        days_match = re.search(r"(\d+)\s*day", text_lower)
        if days_match:
            self.current_days = int(days_match.group(1))
        elif "week" in text_lower and not days_match:
            self.current_days = 7
        elif "weekend" in text_lower:
            self.current_days = 3

        # Travelers detection
        travelers_match = re.search(r"(\d+)\s*(person|people|traveler|of us|pax)", text_lower)
        if travelers_match:
            self.current_travelers = int(travelers_match.group(1))
        elif "couple" in text_lower or "two of us" in text_lower:
            self.current_travelers = 2
        elif "solo" in text_lower or "alone" in text_lower or "just me" in text_lower:
            self.current_travelers = 1

        # Destination detection (simple heuristic — agent will handle complex cases)
        common_cities = [
            "paris", "tokyo", "goa", "new york", "london", "dubai", "bali",
            "bangkok", "singapore", "jaipur", "mumbai", "delhi", "rome",
            "barcelona", "amsterdam", "prague", "istanbul", "sydney", "seoul"
        ]
        for city in common_cities:
            if city in text_lower:
                self.current_destination = city.title()
                break

    def get_history_for_agent(self) -> List[Dict[str, str]]:
        # Keep last 20 messages to stay within context limits
        return self.conversation_history[-20:]

    def get_context_summary(self) -> str:
        if not self.current_destination and not self.current_days:
            return ""
        parts = []
        if self.current_destination:
            parts.append(f"Destination: {self.current_destination}")
        if self.current_days:
            parts.append(f"Duration: {self.current_days} days")
        if self.current_travelers > 1:
            parts.append(f"Travelers: {self.current_travelers}")
        parts.append(f"Style: {self.current_style}")
        return " | ".join(parts)

    def reset(self):
        self.__init__()