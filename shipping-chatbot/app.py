import asyncio

import streamlit as st

from Agent.agent import shipping_agent
from Agent.deps import ShippingAgentDependencies
from clients.shipping_api import ShippingClient


# ---------------------------------------------------------------------
# Page configuration (must be the first Streamlit command)
# ---------------------------------------------------------------------
st.set_page_config(
    page_title="Shipping Operations Assistant",
    page_icon=":material/local_shipping:",
    layout="wide",
    initial_sidebar_state="expanded",
    menu_items={
        "About": "Internal assistant for shipments, delays, returns, payments and branches.",
    },
)

AVATARS = {"user": ":material/person:", "assistant": ":material/local_shipping:"}

EXAMPLE_QUESTIONS = [
    "Give me an executive summary of the company's situation.",
    "How many shipments are delayed? What action do you suggest?",
    "Which branches need operational follow-up?",
    "What is the payments summary? Is there a financial problem?",
    "Prepare a follow-up message for the branch with the most delays.",
]

async def ask_agent(user_question: str, history: list | None = None):
    """Run the agent with a fresh client, closed automatically at the end."""
    async with ShippingClient.from_env() as client:
        deps = ShippingAgentDependencies(client=client)
        return await shipping_agent.run(user_question, deps=deps, message_history=history)


def render_answer(output) -> None:
    """Show only the answer; put the details in a popover."""
    st.write(output.answer)

    has_details = any([
        output.key_metrics,
        output.operational_insights,
        output.proposed_actions,
        output.draft_messages,
        output.used_data_sources,
    ])
    if not has_details:
        return  # simple answer: no button at all

    with st.popover("Details", icon=":material/info:"):
        if output.key_metrics:
            st.markdown("#### Key metrics")
            for metric in output.key_metrics:
                st.metric(label=metric.name, value=metric.value)
                st.caption(metric.meaning)

        if output.operational_insights:
            st.markdown("#### Operational alerts")
            for insight in output.operational_insights:
                st.markdown(f"**{insight.title}** · severity: `{insight.severity}`")
                st.write(f"**Evidence:** {insight.evidence}")
                st.write(f"**Possible cause:** {insight.possible_cause}")
                st.write(f"**Recommended action:** {insight.recommended_action}")

        if output.proposed_actions:
            st.markdown("#### Proposed actions")
            for action in output.proposed_actions:
                st.markdown(f"**`{action.action_type}`**: {action.description}")

        if output.draft_messages:
            st.markdown("#### Draft messages")
            for draft in output.draft_messages:
                st.markdown(f"**To:** {draft.target} · **Reason:** {draft.reason}")
                st.write(draft.message)

        if output.used_data_sources:
            st.markdown("#### Data sources")
            for source in output.used_data_sources:
                st.write(f"- {source}")


def render_message(message: dict) -> None:
    """Display one message of the conversation."""
    role = message["role"]

    if role == "error":
        st.error(message["content"])
        return

    with st.chat_message(role, avatar=AVATARS[role]):
        if role == "user":
            st.write(message["content"])
        else:
            render_answer(message["content"])


def render_chat_history() -> None:
    """Redraw all previous messages of the conversation."""
    for message in st.session_state.chat:
        render_message(message)



if "chat" not in st.session_state:
    st.session_state.chat = []              # messages shown on screen
if "history" not in st.session_state:
    st.session_state.history = []           # messages remembered by the agent
if "pending_question" not in st.session_state:
    st.session_state.pending_question = None


with st.sidebar:
    st.header("Agent settings")
    st.divider()

    st.subheader("Example questions")
    selected_example = st.radio(
        "Choose a question to try",
        options=EXAMPLE_QUESTIONS,
        index=None,
    )

    if st.button("Use this question") and selected_example:
        st.session_state.pending_question = selected_example

    if st.button("New conversation", icon=":material/restart_alt:"):
        st.session_state.chat = []
        st.session_state.history = []
        st.rerun()



st.title(":material/local_shipping: Shipping Operations Assistant")
st.caption("Ask about shipments, delays, returns, payments and branch performance.")


render_chat_history()


user_question = st.chat_input("Ask a question")

if st.session_state.pending_question:
    user_question = st.session_state.pending_question
    st.session_state.pending_question = None


if user_question:
    user_message = {"role": "user", "content": user_question}
    render_message(user_message)

    with st.spinner("Analyzing the data..."):
        try:
            result = asyncio.run(ask_agent(user_question, st.session_state.history))
        except Exception as error:
            error_message = {"role": "error", "content": f"Something went wrong: {error}"}
            render_message(error_message)
            st.session_state.chat += [user_message, error_message]
        else:
            assistant_message = {"role": "assistant", "content": result.output}
            render_message(assistant_message)
            st.session_state.chat += [user_message, assistant_message]
            st.session_state.history = result.all_messages()