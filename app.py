import streamlit as st
import random
import emoji
from huggingface_hub import InferenceClient
try:
    HF_TOKEN = st.secrets["HF_TOKEN"]
except Exception:
    st.error("HF_TOKEN not found in .streamlit/secrets.toml")
    st.error("Please check file location and key name.")
    st.stop()

client = InferenceClient(token=HF_TOKEN)

if "chat_history" not in st.session_state:
    st.session_state.chat_history = []

if "emotional_diary" not in st.session_state:
    st.session_state.emotional_diary = []

if "mood" not in st.session_state:
    st.session_state.mood = "Normal"

if len(st.session_state.chat_history) == 0:
    welcome = emoji.emojize(
        "Hi sweet friend :seedling::sparkling_heart:\n"
        "I'm MindArt... here to listen quietly whenever you need :ear::purple_heart:\n"
        "How are your thoughts feeling today? :brain::thought_balloon:"
    )
    st.session_state.chat_history.append(("MindArt", welcome))
st.sidebar.header("Mood Tracker")

mood_options = ["Happy", "Normal", "Sad", "Angry"]
current_index = mood_options.index(st.session_state.mood) if st.session_state.mood in mood_options else 1

mood = st.sidebar.radio(
    "How are you, what's the vibe today?",
    mood_options,
    index=current_index
)
st.session_state.mood = mood
st.sidebar.write(f"**Selected mood:** {mood}")

with st.sidebar.expander("Breathe to feel calm 🌬️"):
    st.write("Try this simple breathing:")
    st.write("1. Breathe in slowly → count 1-2-3-4")
    st.write("2. Hold breath → count 1-2-3-4-5-6-7")
    st.write("3. Breathe out slowly → count 1-2-3-4-5-6-7-8")

    if st.button("I want to try now", key="breathe"):
        st.success("Good job! Take it slow... you did great 🫶")

def get_wellness_response(user_message, mood, client):
    system_prompt = f"""
    You are a very gentle, kind mental wellness companion called MindArt.
    Speak softly, use emojis sparingly, be supportive and empathetic.
    Current user mood: {mood}
    Answer in a warm, understanding way. Keep responses short to medium.
    """
    messages = [
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": user_message}
    ]

    try:
        response = client.chat.completions.create(
            model="meta-llama/Llama-3.2-1B-Instruct",
            messages=messages,
            max_tokens=300,
            temperature=0.7
        )
        return response.choices[0].message.content.strip()
    except Exception as e:
        return f"Oops... something went wrong 😔\n({str(e)})"

tab1, tab2, tab3 = st.tabs(["💬 Chat", "📖 Diary", "🌟 Achievements & Inspirations"])

with tab1:
    st.title("Student Wellness Chatbot")
    st.markdown("What's the vibe today? Need someone to talk to? "
                "I'm here to support you with care & help 💜")

    for sender, message in st.session_state.chat_history:
        if sender == "You":
            st.markdown(f"**You:** {message}")
        else:
            st.markdown(f"**MindArt:** {message}")

    user_input = st.text_area(
        "What's bothering you?",
        placeholder="e.g., 'I feel anxious about exams...'",
        height=100
    )
 
if st.button("Send", key="send_message"):
        if user_input.strip():
            # Add user's message
            st.session_state.chat_history.append(("You", user_input))

            with st.spinner("Thinking with empathy..."):
                response = get_wellness_response(
                    user_input,
                    st.session_state.mood,
                    client
                )
                st.session_state.chat_history.append(("MindArt", response))

            # Refresh page to show new messages
            st.rerun()

with tab2:
    st.title("Emotional Diary")
    st.markdown("Unload your thoughts, I'm listening 🫶")

    diary_entry = st.text_area("Daily thoughts", height=150)

    if st.button("Save Entry", key="save_diary"):
        if diary_entry.strip():
            st.session_state.emotional_diary.append(diary_entry)
            st.success("Emotional Diary Saved! 💕")
            st.rerun()

    if st.session_state.emotional_diary:
        st.markdown("### Your Diaries")
        for i, entry in enumerate(st.session_state.emotional_diary, 1):
            st.markdown(f"**Entry {i}:** {entry}")

with tab3:
    st.title("Achievements & Inspirations")
    st.write("You're doing more than you realize. Let's celebrate! ✨")

    st.subheader("Your Little Wins Today")
    achievements = [
        "You opened the app today 🥰",
        "You shared how you feel (that's brave!) 🌱",
        "You tried the breathing exercise 🫂",
        "You survived a tough moment ✨"
    ]
    for ach in achievements:
        st.markdown(f"🏆 **{ach}**")

    if st.button("I did something good today!", key="win"):
        st.success("Yes! You're amazing! 🎉")
        st.balloons()

    st.divider()
    st.subheader("A Little Light for You")

    inspirations = [
        "Every day may not be good, but there's good in every day 🌸",
        "You are growing, even on the days it doesn't feel like it 🌿",
        "Small steps are still steps forward 🐾",
        "You deserve kindness, especially from yourself 💕",
        "This feeling will pass, and brighter days are coming ☀️"
    ]

    if st.button("Show me some inspiration", key="inspo"):
        insp = random.choice(inspirations)
        st.info(insp)