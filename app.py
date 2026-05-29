import streamlit as st

from chatbot import CalmListenerBot, OpenRouterError


def ensure_state() -> None:
    if "messages" not in st.session_state:
        st.session_state.messages = [
            {
                "role": "assistant",
                "content": (
                    "Hi, I am Calm Listener. I can help you slow things down, reflect on what you are feeling, "
                    "and talk through what feels heavy. I am not a licensed therapist."
                ),
            }
        ]


def inject_styles() -> None:
    st.markdown(
        """
        <style>
        .stApp {
            background:
                radial-gradient(circle at top, rgba(206, 226, 255, 0.5), transparent 32%),
                linear-gradient(180deg, #eef4f7 0%, #e4ecef 100%);
        }
        .hero {
            background: linear-gradient(135deg, #dce8ef 0%, #c8d8df 55%, #eaf2f5 100%);
            color: #24353d;
            padding: 1.2rem;
            border-radius: 18px;
            box-shadow: 0 14px 36px rgba(71, 100, 112, 0.18);
            margin-bottom: 1rem;
        }
        .note-card {
            background: rgba(255, 255, 255, 0.72);
            border: 1px solid rgba(141, 168, 177, 0.45);
            padding: 0.9rem 1rem;
            border-radius: 14px;
            color: #31454f;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


def render_sidebar() -> None:
    with st.sidebar:
        st.header("Grounding Prompts")
        try:
            bot = CalmListenerBot()
            st.caption(f"Model: {bot.model}")
        except OpenRouterError:
            st.caption("Model: not configured")
        for prompt in [
            "I have been feeling anxious all week",
            "I feel emotionally numb lately",
            "Help me slow down and sort my thoughts",
        ]:
            if st.button(prompt, use_container_width=True):
                handle_prompt(prompt)
        if st.button("Reset chat", use_container_width=True):
            st.session_state.messages = st.session_state.messages[:1]
            st.rerun()


def render_messages() -> None:
    for message in st.session_state.messages:
        with st.chat_message(message["role"]):
            st.write(message["content"])


def handle_prompt(prompt: str) -> None:
    st.session_state.messages.append({"role": "user", "content": prompt})
    try:
        bot = CalmListenerBot()
        history = [
            {"role": message["role"], "content": message["content"]}
            for message in st.session_state.messages
            if message["role"] in {"user", "assistant"}
        ]
        reply = bot.reply(history)
        st.session_state.messages.append({"role": "assistant", "content": reply})
    except OpenRouterError as exc:
        st.session_state.messages.append({"role": "assistant", "content": f"Configuration/API error: {exc}"})


def main() -> None:
    st.set_page_config(page_title="Calm Listener Bot", page_icon="🌿", layout="centered")
    ensure_state()
    inject_styles()
    st.markdown(
        """
        <div class="hero">
            <h1>Calm Listener Bot</h1>
            <p>A therapist-style Streamlit chatbot with a soft visual tone, reflective support, and OpenRouter-backed responses.</p>
        </div>
        """,
        unsafe_allow_html=True,
    )
    st.markdown(
        '<div class="note-card">This bot offers emotional support and reflection. It is not a licensed therapist or emergency service.</div>',
        unsafe_allow_html=True,
    )
    render_sidebar()
    render_messages()
    try:
        CalmListenerBot()
    except OpenRouterError as exc:
        st.error(f"Set OPENROUTER_API_KEY before chatting. {exc}")
        st.stop()
    if prompt := st.chat_input("Share what is on your mind..."):
        handle_prompt(prompt)
        st.rerun()


if __name__ == "__main__":
    main()
