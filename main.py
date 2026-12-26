import streamlit as st

from audio_recorder_streamlit import audio_recorder

from agents import generate_recipe
from voice import speech_to_text, text_to_speech


# PAGE SETTINGS

st.set_page_config(
    page_title="AI Recipe Generator",
    page_icon="🍳",
    layout="wide"
)


# WEBSITE DESIGN

st.markdown("""
<style>

.stApp {
    background: linear-gradient(
        135deg,
        #fff4e6,
        #fffaf2,
        #fcebd8
    );
    color: #392719;
}

.block-container {
    max-width: 1200px;
    padding-top: 2rem;
    padding-bottom: 3rem;
}

.main-title {
    text-align: center;
    font-size: 45px;
    font-weight: 900;
    color: #4a2816;
    margin-bottom: 5px;
}

.main-title span {
    color: #f07824;
}

.subtitle {
    text-align: center;
    color: #80634e;
    font-size: 17px;
    margin-bottom: 30px;
}

.feature-card {
    background: rgba(255,255,255,0.9);
    padding: 20px;
    border-radius: 18px;
    border: 1px solid #f1d5b9;
    box-shadow: 0 5px 18px rgba(100,60,20,0.07);
    margin-bottom: 15px;
}

.feature-card h3 {
    color: #e96d20;
    font-size: 20px;
}

.feature-card p {
    color: #70523c;
    font-size: 14px;
}

.stTextArea textarea,
.stTextInput input {
    background: white !important;
    border: 1px solid #e9c9aa !important;
    border-radius: 12px !important;
    color: #392719 !important;
}

.stButton > button {
    background: linear-gradient(
        90deg,
        #f07824,
        #f69b40
    );
    color: white;
    border: none;
    border-radius: 12px;
    padding: 12px 20px;
    font-weight: bold;
    min-height: 48px;
}

.stButton > button:hover {
    background: #d85e13;
    color: white;
}

.recipe-card {
    background: white;
    border-radius: 20px;
    padding: 25px;
    border: 1px solid #f1d5b9;
    box-shadow: 0 8px 25px rgba(80,50,20,0.08);
    margin-top: 15px;
}

.footer {
    text-align: center;
    color: #98765a;
    padding: 25px;
    font-size: 14px;
}

</style>
""", unsafe_allow_html=True)


# WEBSITE HEADING

st.markdown("""
<div class="main-title">
    🍳 AI <span>Recipe</span> Generator
</div>

<div class="subtitle">
    Cook Smart, Eat Happy!
    <br>
    Your personal AI-powered cooking assistant
</div>
""", unsafe_allow_html=True)


# FEATURE SECTION

st.markdown("""
<div class="feature-card">

<h3>
🤖 Agentic AI &nbsp; | &nbsp;
📚 RAG &nbsp; | &nbsp;
🎤 Voice AI
</h3>

<p>
Smart recipe suggestions • Knowledge-based search
• Voice-controlled cooking assistant
</p>

</div>
""", unsafe_allow_html=True)


# MAIN LAYOUT

left, right = st.columns([1, 1])


# INPUT SECTION

with left:

    st.subheader("🥕 Your Ingredients")

    ingredients = st.text_area(
        "Enter ingredients available in your kitchen",
        placeholder="Example: Potato, onion, tomato, rice...",
        height=120
    )

    preference = st.selectbox(
        "Choose Food Preference",
        [
            "Vegetarian",
            "Vegan",
            "Non-Vegetarian",
            "Any"
        ]
    )

    allergies = st.text_input(
        "Allergies or food restrictions",
        placeholder="Example: Peanuts, milk..."
    )

    st.markdown("### 🎤 Voice Assistant")

    audio_bytes = audio_recorder(
        text="Click to record your ingredients",
        recording_color="#e85d04",
        neutral_color="#f07824",
        icon_name="microphone",
        icon_size="2x"
    )

    if audio_bytes:

        st.audio(audio_bytes, format="audio/wav")

        if st.button("Convert Voice to Text"):

            with st.spinner("Understanding your voice..."):

                voice_text = speech_to_text(audio_bytes)

                if voice_text.startswith("Sorry") or voice_text.startswith("Speech"):
                    st.warning(voice_text)
                else:
                    st.session_state["voice_ingredients"] = voice_text
                    st.success("Voice converted successfully!")
                    st.write("Recognized:", voice_text)

    if "voice_ingredients" in st.session_state:
        st.info(
            "Voice ingredients: "
            + st.session_state["voice_ingredients"]
        )

    generate_button = st.button(
        "🍳 Generate My Recipe",
        use_container_width=True
    )


# OUTPUT SECTION

with right:

    st.subheader("🍽️ Your Recipe")

    if generate_button:

        final_ingredients = ingredients.strip()

        if "voice_ingredients" in st.session_state:
            if not final_ingredients:
                final_ingredients = st.session_state["voice_ingredients"]

        if not final_ingredients:

            st.warning("Please enter ingredients or record your voice.")

        else:

            with st.spinner("AI Chef is preparing your recipe..."):

                try:

                    result = generate_recipe(
                        final_ingredients,
                        preference,
                        allergies
                    )

                    st.session_state["recipe_result"] = result

                except Exception as error:

                    st.error(f"Something went wrong: {error}")

    if "recipe_result" in st.session_state:

        st.markdown(
            '<div class="recipe-card">',
            unsafe_allow_html=True
        )

        st.markdown(st.session_state["recipe_result"])

        st.markdown(
            '</div>',
            unsafe_allow_html=True
        )

        if st.button("🔊 Listen to Recipe"):

            with st.spinner("Creating voice output..."):

                audio_output = text_to_speech(
                    st.session_state["recipe_result"]
                )

                if audio_output:
                    st.audio(audio_output, format="audio/mp3")
                else:
                    st.warning("Voice output could not be created.")


# FOOTER

st.markdown("""
<div class="footer">

🍴 Good Food • Good Mood • Powered by AI

<br><br>

Built with Python | Streamlit | CrewAI |
LangChain | ChromaDB | Gemini

</div>
""", unsafe_allow_html=True)