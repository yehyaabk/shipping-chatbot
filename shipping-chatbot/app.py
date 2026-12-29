import streamlit as st 

from Agent.agent import shipping_agent, create_agent_deps

st.set_page_config(
    page_title="Shipping Operations Assistant",   # text in the browser tab
    page_icon=":material/local_shipping:",        # icon in the browser tab
    layout="wide",                                # "centered" (default) or "wide"
    initial_sidebar_state="expanded",             # "auto", "expanded" or "collapsed"
    menu_items={                                  # the ⋮ menu at the top right
        "About": "Internal assistant for shipments, delays, returns, payments and branches.",
    },
)


with st.sidebar:
    st.header("Agent settings")

    st.divider()

    st.subheader("Example questions")
    example_questions = [
        "Give me an executive summary of the company's situation.",
        "How many shipments are delayed? What action do you suggest?",
        "Which branches need operational follow-up?",
        "What is the payments summary? Is there a financial problem?",
        "Prepare a follow-up message for the branch with the most delays.",
    ]

    selected_example = st.radio(
        "Choose a question to try",
        options=example_questions,
        index=None
    )

    if st.button("Use this question"):
        if selected_example:
            st.session_state.pending_question = selected_example


question = st.chat_input("Ask a question")

# A question chosen in the sidebar takes priority
if st.session_state.get("pending_question"):
    question = st.session_state.pending_question
    st.session_state.pending_question = None


if question:
    with st.chat_message("user", avatar=":material/person:"):
        st.write(question)

    with st.chat_message("assistant", avatar=":material/local_shipping:"):
        with st.spinner("Analyzing the data..."):
            deps = create_agent_deps()
            response = shipping_agent.run_sync(question, deps=deps)
        st.write(response.output.answer)
    