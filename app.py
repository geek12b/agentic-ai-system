import time
import streamlit as st
from src.agent import run_agent

st.set_page_config(
    page_title="Agentic AI System",
    page_icon="🤖",
    layout="wide",
)


def initialize_session():
    if "messages" not in st.session_state:
        st.session_state.messages = []


def render_tool_trace(trace, elapsed_time=None):
    if not trace:
        return
    st.markdown("### Agent Execution")

    for index, step in enumerate(trace, start=1):
        tool_name = step.get("tool", "Unknown tool")
        arguments = step.get("arguments", {})
        result = step.get("result", "")

        if tool_name == "calculator":
            display_name = "Calculator"
        elif tool_name == "get_time":
            display_name = "Time"
        elif tool_name == "search_research":
            display_name = "Research Search"
        else:
            display_name = tool_name.replace("_", " ").title()

        with st.container(border=True):
            col1, col2 = st.columns([4, 1])

            with col1:
                st.markdown(
                    f"**Step {index} · {display_name}**"
                )

            with col2:
                st.markdown("🟢 **Success**")

            st.markdown("**Input**")

            if isinstance(arguments, dict):
                for key, value in arguments.items():
                    st.code(f"{key}: {value}", language="text")
            else:
                st.code(str(arguments), language="text")

            st.markdown("**Result**")
            st.code(str(result), language="text")

    if elapsed_time is not None:
        st.caption(
            f"Completed in {elapsed_time:.2f} seconds · "
            f"{len(trace)} tool call(s)"
        )


def main():
    initialize_session()
    st.title("🤖 Agentic AI System")

    st.caption(
        "Local-first AI agent with structured tool calling, "
        "multi-tool orchestration, and RAG integration."
    )

    with st.sidebar:
        st.header("Agent")

        st.write("**Model:** Qwen3 8B")
        st.write("**Runtime:** Ollama")
        st.write("**Tools:** 3")
        st.write("**Architecture:** Custom agent loop")

        st.divider()

        st.markdown("**Available Tools**")

        st.write("🧮 Calculator")
        st.write("🕒 Time")
        st.write("📚 Research Search")

        st.divider()

        if st.button(
            "Clear conversation",
            use_container_width=True,
        ):
            st.session_state.messages = []
            st.rerun()

        st.divider()

        st.caption("Project 2 · Agentic AI System")
        st.caption("Portfolio AI Engineering Project")

    for message in st.session_state.messages:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])

            if message["role"] == "assistant":
                trace = message.get("trace")

                if trace:
                    render_tool_trace(
                        trace,
                        message.get("elapsed_time"),
                    )

    user_message = st.chat_input(
        "Ask the agent something..."
    )

    if not user_message:
        return

    st.session_state.messages.append(
        {
            "role": "user",
            "content": user_message,
        }
    )

    with st.chat_message("user"):
        st.markdown(user_message)

    with st.chat_message("assistant"):
        with st.spinner("Agent is working..."):
            start_time = time.perf_counter()

            result = run_agent(
                user_message,
                return_trace=True,
                verbose=False,
            )

            elapsed_time = time.perf_counter() - start_time

        answer = result["answer"]
        trace = result["trace"]

        st.markdown(answer)

        if trace:
            render_tool_trace(
                trace,
                elapsed_time,
            )

    st.session_state.messages.append(
        {
            "role": "assistant",
            "content": answer,
            "trace": trace,
            "elapsed_time": elapsed_time,
        }
    )


if __name__ == "__main__":
    main()
