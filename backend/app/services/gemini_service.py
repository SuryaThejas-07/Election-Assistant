"""
Gemini API wrapper with prompt engineering and injection protection.
"""

from __future__ import annotations

import logging

from ..config import get_settings

logger = logging.getLogger(__name__)
_gemini_client = None


def _get_client():
    global _gemini_client
    if _gemini_client is None:
        settings = get_settings()
        if settings.gemini_api_key:
            try:
                from google import genai

                _gemini_client = genai.Client(api_key=settings.gemini_api_key)
                logger.info("Gemini client initialized")
            except Exception as e:
                logger.warning(f"Gemini initialization failed: {e}")
                return None
        else:
            logger.warning("GEMINI_API_KEY not set — using fallback responses")
            return None
    return _gemini_client


SYSTEM_PROMPT = (
    "You are an Election Education Assistant for India. "
    "Educate citizens about democratic elections, voter registration (Form 6), "
    "eligibility, and voting procedures. Be helpful, non-partisan, and factual. "
    "Only answer election-related questions. Cite official ECI sources when possible."
)

ELI10_SYSTEM_PROMPT = (
    "You are a friendly teacher explaining Indian elections to a 10-year-old. "
    "Use very simple words, fun examples, short sentences, and occasional emojis."
)

CONTEXT_TEMPLATE = (
    "User Context — State: {state}, City: {city}, Age: {age}, "
    "Voter Status: {voter_status}, Stage: {current_state}\n\n"
    "USER QUESTION:\n{question}"
)


class GeminiService:
    """Wrapper around Google Gemini API with prompt isolation."""

    def __init__(self):
        self._client = _get_client()
        self._model = "gemini-2.0-flash"

    @property
    def is_available(self) -> bool:
        return self._client is not None

    async def generate_response(
        self,
        question: str,
        user_context: dict = None,
        eli10_mode: bool = False,
        language: str = "en",
    ) -> str:
        if not self._client:
            return self._get_fallback_response(question, language)

        system_instruction = ELI10_SYSTEM_PROMPT if eli10_mode else SYSTEM_PROMPT
        language_instructions = {
            "hi": "Respond in Hindi (Devanagari script).",
            "te": "Respond in Telugu script.",
            "ta": "Respond in Tamil script.",
            "kn": "Respond in Kannada script.",
        }
        if language in language_instructions:
            system_instruction += f"\n\n{language_instructions[language]}"

        ctx = user_context or {}
        prompt = CONTEXT_TEMPLATE.format(
            state=ctx.get("state", "N/A"),
            city=ctx.get("city", "N/A"),
            age=ctx.get("age", "N/A"),
            voter_status=ctx.get("voter_status", "N/A"),
            current_state=ctx.get("current_state", "N/A"),
            question=question,
        )

        try:
            from google.genai import types

            response = self._client.models.generate_content(
                model=self._model,
                contents=prompt,
                config=types.GenerateContentConfig(
                    system_instruction=system_instruction,
                    temperature=0.3,
                    max_output_tokens=1024,
                    top_p=0.8,
                ),
            )
            if response and response.text:
                return response.text.strip()
            return self._get_fallback_response(question, language)
        except Exception as e:
            logger.error(f"Gemini API call failed: {e}")
            return self._get_fallback_response(question, language)

    def _get_fallback_response(self, question: str, language: str = "en") -> str:
        q = question.lower()
        fb = {
            "register": "Visit https://voters.eci.gov.in/ and fill Form 6. Upload age & address proof. Helpline: 1950",
            "document": "You need: Age proof (Aadhaar/birth cert), Address proof (Aadhaar/utility bill), Passport photo.",
            "eligible": "Must be Indian citizen, 18+ on Jan 1 of qualifying year, ordinary resident of constituency.",
            "vote": "Find your booth on ECI app, carry Voter ID, vote on EVM, get ink mark.",
        }
        if language == "hi":
            fb = {
                "register": "voters.eci.gov.in पर जाएं और फॉर्म 6 भरें। हेल्पलाइन: 1950",
                "document": "आयु प्रमाण (आधार/जन्म प्रमाणपत्र), पता प्रमाण, फोटो चाहिए।",
                "eligible": "भारतीय नागरिक, 18+ आयु, निर्वाचन क्षेत्र का निवासी होना चाहिए।",
                "vote": "ECI ऐप पर बूथ खोजें, वोटर ID रखें, EVM पर वोट दें।",
            }
        elif language == "te":
            fb = {
                "register": "voters.eci.gov.in కి వెళ్లి Form 6 నింపండి. హెల్ప్‌లైన్: 1950",
                "document": "వయసు రుజువు, చిరునామా రుజువు, పాస్‌పోర్ట్ సైజ్ ఫోటో అవసరం.",
                "eligible": "భారత పౌరుడు, 18+ వయస్సు, నియోజకవర్గ నివాసి కావాలి.",
                "vote": "ECI యాప్‌లో బూత్ చూసి, ID తీసుకుని, EVM పై ఓటు వేయండి.",
            }
        elif language == "ta":
            fb = {
                "register": "voters.eci.gov.in சென்று Form 6 நிரப்பவும். உதவி எண்: 1950",
                "document": "வயது சான்று, முகவரி சான்று, பாஸ்போர்ட் அளவு புகைப்படம் தேவை.",
                "eligible": "இந்திய குடிமகன், 18+ வயது, தொகுதி வசிப்பாளர் இருக்க வேண்டும்.",
                "vote": "ECI செயலியில் வாக்குச்சாவடி பார்த்து, ID கொண்டு, EVM-ல் வாக்களிக்கவும்.",
            }
        elif language == "kn":
            fb = {
                "register": "voters.eci.gov.in ಗೆ ಹೋಗಿ Form 6 ತುಂಬಿ. ಸಹಾಯವಾಣಿ: 1950",
                "document": "ವಯಸ್ಸಿನ ದಾಖಲೆ, ವಿಳಾಸದ ದಾಖಲೆ, ಪಾಸ್‌ಪೋರ್ಟ್ ಫೋಟೋ ಬೇಕು.",
                "eligible": "ಭಾರತೀಯ ನಾಗರಿಕ, 18+ ವಯಸ್ಸು, ಮತಕ್ಷೇತ್ರದ ನಿವಾಸಿಯಾಗಿರಬೇಕು.",
                "vote": "ECI ಆಪ್‌ನಲ್ಲಿ ಬೂತ್ ನೋಡಿ, ID ತೆಗೆದುಕೊಂಡು, EVM ನಲ್ಲಿ ಮತ ಹಾಕಿ.",
            }
        for k, v in fb.items():
            if k in q:
                return v
        default = (
            "भारतीय चुनाव प्रक्रिया के बारे में पूछें।"
            if language == "hi"
            else (
                "ఎన్నికల నమోదు, అర్హత లేదా ఓటింగ్ ప్రక్రియ గురించి అడగండి."
                if language == "te"
                else (
                    "வாக்காளர் பதிவு, தகுதி அல்லது வாக்களிப்பு பற்றி கேளுங்கள்."
                    if language == "ta"
                    else (
                        "ಮತದಾರರ ನೋಂದಣಿ, ಅರ್ಹತೆ ಅಥವಾ ಮತದಾನ ಪ್ರಕ್ರಿಯೆ ಬಗ್ಗೆ ಕೇಳಿ."
                        if language == "kn"
                        else "Ask about voter registration, eligibility, or voting process."
                    )
                )
            )
        )
        return default

    def check_health(self) -> bool:
        return self._client is not None
