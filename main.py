import asyncio
import uuid
from dotenv import load_dotenv
from agents import Runner
from agents.tracing import set_trace_processors
from hr_agents.orchestrator import orchestrator_agent
from tracing.langfuse_setup import get_langfuse_client, score_response, flush
from tracing.langfuse_processor import LangfuseTracingProcessor

load_dotenv()

langfuse = get_langfuse_client()


async def run_onboarding_session(employee_id: str | None = None):
    if not employee_id:
        employee_id = str(uuid.uuid4())[:8]

    session_trace = langfuse.trace(
        name="onboarding-session",
        user_id=employee_id,
        metadata={"session_type": "hr_onboarding"},
    )

    print(f"\nHR Onboarding Assistant — Session ID: {employee_id}")
    print("Type 'exit' to end the session.\n")

    conversation_history = []

    while True:
        user_input = input("You: ").strip()

        if user_input.lower() in ("exit", "quit", "bye"):
            print("Assistant: Goodbye! Best of luck with your onboarding.")
            break

        if not user_input:
            continue

        conversation_history.append({"role": "user", "content": user_input})

        span = session_trace.span(
            name="agent-turn",
            input={"message": user_input},
            metadata={"employee_id": employee_id},
        )

        try:
            processor = LangfuseTracingProcessor(span)
            set_trace_processors([processor])

            result = await Runner.run(
                orchestrator_agent,
                input=conversation_history,
            )

            set_trace_processors([])
            response_text = result.final_output
            span.end(output={"response": response_text}, level="DEFAULT")
            conversation_history = result.to_input_list()
            print(f"\nAssistant: {response_text}\n")

        except Exception as e:
            set_trace_processors([])
            span.end(output={"error": str(e)}, level="ERROR")
            print(f"\nAssistant: I encountered an error. Please try again. ({e})\n")

    session_trace.update(
        output={"turns": len([m for m in conversation_history if m.get("role") == "user"])},
        metadata={"completed": True},
    )

    flush()


if __name__ == "__main__":
    asyncio.run(run_onboarding_session())
