
import streamlit as st
from google import genai
from google.genai import errors


def get_chatbot_response(user_message, language="English", chat_history=None):

    try:
        client = genai.Client(
            api_key=st.secrets["GEMINI_API_KEY"]
        )

        chat_history = chat_history or []

        prompt = f"""
You are Cooksy AI, a friendly and helpful cooking assistant.

Reply in this language: {language}

User question: {user_message}

Give clear, useful and friendly cooking advice.
"""

        response = client.models.generate_content(
            model="gemini-3.5-flash-lite",
            contents=prompt
        )

        if response and response.text:
            return response.text.strip()

        return "માફ કરશો! અત્યારે હું જવાબ આપી શકતો નથી. થોડી વાર પછી ફરી પ્રયાસ કરશો. 😊"

    
    except errors.APIError as e:

        error_message = str(e)

        if "503" in error_message or "UNAVAILABLE" in error_message:
            messages = {
                "English": "Sorry! Cooksy AI is experiencing high demand right now. Please try again in a little while. 😊",
                "Hindi": "माफ़ कीजिए! अभी Cooksy AI पर ज़्यादा लोड है। कृपया थोड़ी देर बाद फिर से कोशिश करें। 😊",
                "Gujarati": "માફ કરશો! અત્યારે Cooksy AI પર વધારે લોડ છે. થોડી વાર પછી ફરી પ્રયાસ કરશો. 😊"
            }
            return messages.get(language, messages["English"])

        return "Sorry! Something went wrong. Please try again."

    except Exception:
        messages = {
            "English": "Sorry! Cooksy AI is temporarily unavailable. Please try again later. 😊",
            "Hindi": "माफ़ कीजिए! Cooksy AI अभी उपलब्ध नहीं है। कृपया बाद में कोशिश करें। 😊",
            "Gujarati": "માફ કરશો! અત્યારે Cooksy AI ઉપલબ્ધ નથી. થોડી વાર પછી ફરી પ્રયાસ કરશો. 😊"
        }
        return messages.get(language, messages["English"])

