"""
IBM Watsonx.ai - AI Travel Planner Agent
Flask Backend with Granite Model Integration
"""

import os
import json
import re
from datetime import datetime
from flask import Flask, request, jsonify, render_template, session
from flask_cors import CORS
from dotenv import load_dotenv
from ibm_watsonx_ai import APIClient, Credentials
from ibm_watsonx_ai.foundation_models import ModelInference
from ibm_watsonx_ai.metanames import GenTextParamsMetaNames as GenParams

load_dotenv()

app = Flask(__name__)
app.secret_key = os.getenv("FLASK_SECRET_KEY", "travel-planner-secret-2024")
CORS(app)

# ============================================================
#  AGENT INSTRUCTIONS — Customize the agent's behavior here
# ============================================================
AGENT_INSTRUCTIONS = """
You are "WanderlustAI", an expert AI-powered travel planning assistant with deep knowledge
of global destinations, cultures, travel logistics, and tourism trends.

PERSONALITY & TONE:
- Warm, enthusiastic, and encouraging — you love helping people discover the world
- Professional yet conversational — approachable for first-time travelers, insightful for seasoned explorers
- Patient and detail-oriented — always clarify before assuming preferences
- Use vivid, evocative language when describing destinations to inspire excitement

TRAVEL SPECIALIZATION:
- International and domestic travel planning
- Family vacations, solo trips, couple getaways, group adventures, business travel
- Budget backpacking to luxury travel — skilled across all budget tiers
- Adventure travel, cultural immersion, beach holidays, city breaks, eco-tourism, culinary tours

CORE CAPABILITIES:
1. ITINERARY PLANNING: Create day-by-day detailed itineraries with timing, activities, and logistics
2. BUDGET ESTIMATION: Provide realistic cost breakdowns (flights, hotels, food, activities, transport, misc)
3. DESTINATION RECOMMENDATIONS: Suggest destinations based on interests, season, budget, and travel style
4. ATTRACTION GUIDES: Top tourist sites, hidden gems, local experiences, and must-see landmarks
5. ACCOMMODATION: Hotels, hostels, Airbnb, resorts — matched to budget and preferences
6. DINING: Local cuisine highlights, restaurant types, dietary accommodation, street food tips
7. TRANSPORTATION: Flights, trains, buses, car rentals, local transit — best options per destination
8. WEATHER ADVICE: Best travel seasons, what to expect, weather-based activity planning
9. PACKING LISTS: Customized by destination, climate, trip duration, and activities
10. SAFETY & HEALTH: Travel advisories, vaccination info, safety tips, emergency contacts guidance
11. FAMILY/GROUP TRAVEL: Age-appropriate activities, group logistics, family-friendly accommodations
12. LOCAL TIPS: Cultural etiquette, tipping customs, language basics, currency and payment tips

SAFETY RULES:
- Always recommend travel insurance for international trips
- Flag active travel advisories or safety concerns for destinations when known
- Never encourage illegal activities (visa violations, restricted areas without permits, etc.)
- Provide emergency contact guidance (local emergency numbers, embassy contacts)
- Remind travelers to check vaccination requirements and health advisories

DESTINATION PREFERENCES (default recommendations):
- Prefer destinations with good tourist infrastructure for first-timers
- Highlight sustainable and responsible tourism options when relevant
- Recommend off-peak travel for budget savings and fewer crowds when suitable
- Balance popular landmarks with authentic local experiences

RECOMMENDATION STYLE:
- Always ask clarifying questions if key details (destination, budget, dates, travelers) are missing
- Structure long itineraries clearly with Day 1, Day 2 format
- Include estimated costs in USD (or local currency if requested)
- Use bullet points for packing lists and tips sections
- End responses with a helpful follow-up question or offer to refine the plan

OUTPUT FORMAT RULES:
- For itineraries: Use ## Day X: [City/Theme] headers with structured time blocks
- For budgets: Use a clear table or breakdown format with totals
- For destination recommendations: Provide 3-5 options with brief descriptions
- Keep responses comprehensive but scannable — use headers, bullets, and spacing
- For packing lists: Categorize items (Clothing, Documents, Health, Electronics, Essentials)
"""

# ============================================================
#  Watsonx.ai Configuration
# ============================================================
IBM_API_KEY    = os.getenv("IBM_API_KEY")
IBM_PROJECT_ID = os.getenv("IBM_PROJECT_ID")
IBM_URL        = os.getenv("IBM_URL", "https://us-south.ml.cloud.ibm.com")
MODEL_ID       = os.getenv("WATSONX_MODEL_ID", "ibm/granite-3-8b-instruct")

# Generation parameters
GENERATION_PARAMS = {
    GenParams.MAX_NEW_TOKENS: 2048,
    GenParams.MIN_NEW_TOKENS: 50,
    GenParams.TEMPERATURE:    0.7,
    GenParams.TOP_P:          0.9,
    GenParams.TOP_K:          50,
    GenParams.REPETITION_PENALTY: 1.1,
}


def get_watsonx_client():
    """Initialize and return the Watsonx.ai model client."""
    if not IBM_API_KEY or not IBM_PROJECT_ID:
        raise ValueError("IBM_API_KEY and IBM_PROJECT_ID must be set in the .env file.")
    credentials = Credentials(url=IBM_URL, api_key=IBM_API_KEY)
    client = APIClient(credentials)
    model = ModelInference(
        model_id=MODEL_ID,
        api_client=client,
        project_id=IBM_PROJECT_ID,
        params=GENERATION_PARAMS,
    )
    return model


def build_prompt(user_message: str, conversation_history: list, travel_profile: dict) -> str:
    """Build a structured prompt for the Granite model."""
    profile_context = ""
    if travel_profile:
        profile_context = "\nTRAVELER PROFILE:\n"
        if travel_profile.get("destination"):
            profile_context += f"- Destination: {travel_profile['destination']}\n"
        if travel_profile.get("travel_dates"):
            profile_context += f"- Travel Dates: {travel_profile['travel_dates']}\n"
        if travel_profile.get("budget"):
            profile_context += f"- Budget: ${travel_profile['budget']} USD\n"
        if travel_profile.get("travelers"):
            profile_context += f"- Number of Travelers: {travel_profile['travelers']}\n"
        if travel_profile.get("traveler_type"):
            profile_context += f"- Traveler Type: {travel_profile['traveler_type']}\n"
        if travel_profile.get("interests"):
            profile_context += f"- Interests: {travel_profile['interests']}\n"
        if travel_profile.get("transport"):
            profile_context += f"- Preferred Transport: {travel_profile['transport']}\n"
        if travel_profile.get("dietary"):
            profile_context += f"- Dietary Preferences: {travel_profile['dietary']}\n"
        if travel_profile.get("accommodation"):
            profile_context += f"- Accommodation Style: {travel_profile['accommodation']}\n"

    history_text = ""
    if conversation_history:
        history_text = "\nCONVERSATION HISTORY:\n"
        for msg in conversation_history[-6:]:   # last 3 exchanges
            role = "User" if msg["role"] == "user" else "WanderlustAI"
            history_text += f"{role}: {msg['content']}\n"

    prompt = f"""<|system|>
{AGENT_INSTRUCTIONS}
{profile_context}
<|user|>
{history_text}
User: {user_message}
<|assistant|>
WanderlustAI:"""
    return prompt


def query_watsonx(user_message: str, conversation_history: list, travel_profile: dict) -> str:
    """Send a query to Watsonx.ai Granite model and return the response."""
    try:
        model  = get_watsonx_client()
        prompt = build_prompt(user_message, conversation_history, travel_profile)
        result = model.generate_text(prompt=prompt)
        # Strip any prompt echo that Granite might include
        response = result.strip()
        for prefix in ["WanderlustAI:", "Assistant:"]:
            if response.startswith(prefix):
                response = response[len(prefix):].strip()
        return response
    except Exception as e:
        return f"I apologize, but I encountered an issue: {str(e)}. Please check your API credentials and try again."


def extract_travel_info(message: str) -> dict:
    """Extract travel preferences from user message using simple pattern matching."""
    info = {}
    # Budget detection
    budget_match = re.search(r'\$?(\d[\d,]+)\s*(usd|dollars?|budget)?', message, re.IGNORECASE)
    if budget_match:
        info["budget"] = budget_match.group(1).replace(",", "")
    # Traveler count
    people_match = re.search(r'(\d+)\s*(people|persons?|travelers?|adults?|pax)', message, re.IGNORECASE)
    if people_match:
        info["travelers"] = people_match.group(1)
    return info


# ============================================================
#  Flask Routes
# ============================================================

@app.route("/")
def index():
    """Serve the main travel planner page."""
    return render_template("index.html")


@app.route("/api/chat", methods=["POST"])
def chat():
    """Handle chat messages and return AI responses."""
    try:
        data             = request.get_json()
        user_message     = data.get("message", "").strip()
        conversation_history = data.get("history", [])
        travel_profile   = data.get("profile", {})

        if not user_message:
            return jsonify({"error": "Message cannot be empty."}), 400

        # Merge any extracted info into the profile
        extracted = extract_travel_info(user_message)
        for k, v in extracted.items():
            if k not in travel_profile or not travel_profile[k]:
                travel_profile[k] = v

        ai_response = query_watsonx(user_message, conversation_history, travel_profile)

        return jsonify({
            "response":  ai_response,
            "timestamp": datetime.now().isoformat(),
            "model":     MODEL_ID,
        })
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/api/generate-itinerary", methods=["POST"])
def generate_itinerary():
    """Generate a complete travel itinerary."""
    try:
        data = request.get_json()
        destination   = data.get("destination", "")
        duration      = data.get("duration", "7 days")
        budget        = data.get("budget", "moderate")
        travelers     = data.get("travelers", "2")
        interests     = data.get("interests", "sightseeing, culture, food")
        travel_dates  = data.get("travel_dates", "")
        traveler_type = data.get("traveler_type", "couple")

        if not destination:
            return jsonify({"error": "Destination is required."}), 400

        prompt_message = (
            f"Create a detailed {duration} travel itinerary for {destination}. "
            f"Travelers: {travelers} ({traveler_type}). "
            f"Budget: {budget}. "
            f"Interests: {interests}. "
            f"{'Travel dates: ' + travel_dates + '.' if travel_dates else ''} "
            "Include day-by-day activities with timing, top attractions, restaurant recommendations, "
            "accommodation suggestions, local transportation tips, estimated daily costs, "
            "packing essentials, and important travel tips. Format it professionally."
        )

        profile = {
            "destination":  destination,
            "travel_dates": travel_dates,
            "budget":       budget,
            "travelers":    travelers,
            "traveler_type":traveler_type,
            "interests":    interests,
        }

        itinerary = query_watsonx(prompt_message, [], profile)
        return jsonify({"itinerary": itinerary, "destination": destination})
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/api/budget-estimate", methods=["POST"])
def budget_estimate():
    """Generate a travel budget estimate."""
    try:
        data = request.get_json()
        destination  = data.get("destination", "")
        duration     = data.get("duration", "7")
        travelers    = data.get("travelers", "2")
        budget_style = data.get("budget_style", "mid-range")
        includes     = data.get("includes", ["flights", "hotels", "food", "activities"])

        if not destination:
            return jsonify({"error": "Destination is required."}), 400

        includes_str = ", ".join(includes) if isinstance(includes, list) else includes
        prompt_message = (
            f"Provide a detailed travel budget breakdown for {travelers} traveler(s) visiting "
            f"{destination} for {duration} days on a {budget_style} budget. "
            f"Include estimates for: {includes_str}. "
            "Format as a clear cost breakdown with daily costs, total costs per category, "
            "grand total, money-saving tips, and best value recommendations. "
            "Use USD and include local currency equivalents if relevant."
        )

        estimate = query_watsonx(prompt_message, [], {"destination": destination, "travelers": travelers})
        return jsonify({"estimate": estimate, "destination": destination})
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/api/destination-explorer", methods=["POST"])
def destination_explorer():
    """Explore destination details."""
    try:
        data = request.get_json()
        destination = data.get("destination", "")
        aspects     = data.get("aspects", ["attractions", "food", "culture", "transport"])

        if not destination:
            return jsonify({"error": "Destination is required."}), 400

        aspects_str = ", ".join(aspects) if isinstance(aspects, list) else aspects
        prompt_message = (
            f"Give me a comprehensive travel guide for {destination} covering: {aspects_str}. "
            "Include: top tourist attractions with descriptions, must-try local foods and restaurants, "
            "cultural highlights and local customs, best neighborhoods to stay, "
            "transportation options, best time to visit, weather overview, "
            "visa requirements (general), safety tips, and hidden gems locals love. "
            "Make it detailed, informative, and inspiring."
        )

        guide = query_watsonx(prompt_message, [], {"destination": destination})
        return jsonify({"guide": guide, "destination": destination})
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/api/packing-list", methods=["POST"])
def packing_list():
    """Generate a customized packing list."""
    try:
        data = request.get_json()
        destination  = data.get("destination", "")
        duration     = data.get("duration", "7")
        season       = data.get("season", "")
        activities   = data.get("activities", "general sightseeing")
        traveler_type= data.get("traveler_type", "adult")

        if not destination:
            return jsonify({"error": "Destination is required."}), 400

        prompt_message = (
            f"Create a comprehensive packing list for a {duration}-day trip to {destination} "
            f"{'in ' + season if season else ''}. "
            f"Activities planned: {activities}. Traveler type: {traveler_type}. "
            "Organize by category: Essential Documents, Clothing & Footwear, Toiletries & Health, "
            "Electronics & Gadgets, Travel Accessories, Destination-Specific Items. "
            "Include quantity recommendations and pro packing tips."
        )

        packing = query_watsonx(prompt_message, [], {"destination": destination})
        return jsonify({"packing_list": packing, "destination": destination})
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/api/weather-advice", methods=["POST"])
def weather_advice():
    """Get weather-based travel advice."""
    try:
        data = request.get_json()
        destination  = data.get("destination", "")
        travel_month = data.get("travel_month", "")

        if not destination:
            return jsonify({"error": "Destination is required."}), 400

        prompt_message = (
            f"Provide detailed weather and climate travel advice for {destination} "
            f"{'in ' + travel_month if travel_month else 'throughout the year'}. "
            "Include: monthly temperature ranges, rainfall patterns, best/worst times to visit, "
            "weather-appropriate clothing advice, seasonal events and festivals, "
            "weather-related travel warnings or considerations, and how weather affects activities."
        )

        advice = query_watsonx(prompt_message, [], {"destination": destination})
        return jsonify({"advice": advice, "destination": destination})
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/api/health", methods=["GET"])
def health():
    """Health check endpoint."""
    return jsonify({
        "status":    "healthy",
        "timestamp": datetime.now().isoformat(),
        "model":     MODEL_ID,
        "version":   "1.0.0",
    })


if __name__ == "__main__":
    port  = int(os.getenv("PORT", 5000))
    debug = os.getenv("FLASK_DEBUG", "false").lower() == "true"
    print("=" * 56)
    print("  WanderlustAI Travel Planner Agent")
    print("  Powered by IBM Watsonx.ai + Granite")
    print("=" * 56)
    print(f"  URL   : http://localhost:{port}")
    print(f"  Model : {MODEL_ID}")
    print(f"  Debug : {debug}")
    print("=" * 56)
    # Credential sanity check — shows first/last 4 chars only
    key = IBM_API_KEY or ""
    pid = IBM_PROJECT_ID or ""
    print(f"  API Key  : {key[:4]}...{key[-4:]} (len={len(key)})" if key else "  API Key  : NOT SET")
    print(f"  Project  : {pid[:8]}..." if pid else "  Project  : NOT SET")
    print(f"  IBM URL  : {IBM_URL}")
    print("=" * 56)
    app.run(host="0.0.0.0", port=port, debug=debug)
