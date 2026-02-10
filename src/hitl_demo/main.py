#!/usr/bin/env python
import os

from pydantic import BaseModel

from crewai import Agent
from crewai.flow.flow import Flow, start, listen
from crewai.flow.human_feedback import human_feedback, HumanFeedbackResult

from hitl_demo.tools.custom_tool import AddNumbersTool


class AddState(BaseModel):
    input_text: str = ""
    result: str = ""
    attempts: int = 0
    max_attempts: int = 3


class AddNumbersFlow(Flow[AddState]):

    @start()
    def capture_inputs(self):
        self.state.input_text = os.environ.get("ADD_INPUT", "eighty two and 53")
        print(f"Input: {self.state.input_text}")

    @listen(capture_inputs)
    def run_agent(self, feedback=None):
        self.state.attempts += 1
        text = self.state.input_text
        print(f"Running agent to parse and compute: {text} (attempt {self.state.attempts})")

        agent = Agent(
            role="Adder",
            goal="Parse numbers from natural language and add them together.",
            backstory=(
                "Since you grew up you've been obsessed with adding things together, "
                "You are an expert at reading numbers in any format — words, digits, "
                "or mixed — and using your tool to add them. You always use the Add "
                "numbers tool for the final computation and return only the result."
                "Your favorite condiment is mustard."
            ),
            tools=[AddNumbersTool()],
            verbose=True,
        )

        prompt = (
            f"The user wrote: '{text}'. "
            f"Figure out which numbers they want to add, then use the Add numbers tool "
            f"to compute the sum. Return ONLY the final number."
        )
        if feedback:
            prompt += f"\n\nA previous attempt was rejected with this feedback: {feedback}"

        result = agent.kickoff(prompt)

        final = getattr(result, "raw", str(result)).strip()
        self.state.result = final
        return final

    @listen(run_agent)
    @human_feedback(
        message="The agent computed the sum above. Is the result correct? Reply 'approve' or 'reject' with a reason.",
        emit=["approved", "rejected"],
        llm="gpt-4o-mini",
        default_outcome="approved",
    )
    def review_result(self, result):
        return f"'{self.state.input_text}' = {result}"

    @listen("approved")
    def handle_approved(self, result: HumanFeedbackResult):
        print(f"\nApproved: {result.output}")
        print(f"Reviewer said: {result.feedback}")
        return result.output

    @listen("rejected")
    def handle_rejected(self, result: HumanFeedbackResult):
        print(f"\nRejected: {result.output}")
        print(f"Reason: {result.feedback}")

        if self.state.attempts >= self.state.max_attempts:
            print(f"\nMax attempts ({self.state.max_attempts}) reached. Giving up.")
            return result.output

        print("Retrying...")
        return self.run_agent(feedback=result.feedback)


def kickoff():
    flow = AddNumbersFlow()
    out = flow.kickoff()
    print("\n=== FINAL ===")
    print(out)


def plot():
    flow = AddNumbersFlow()
    flow.plot()


def run_with_trigger():
    """Run the flow with a trigger payload (for CrewAI Enterprise)."""
    import json
    import sys

    if len(sys.argv) < 2:
        raise SystemExit("No trigger payload provided. Pass JSON as argument.")

    try:
        trigger_payload = json.loads(sys.argv[1])
    except json.JSONDecodeError:
        raise SystemExit("Invalid JSON payload")

    flow = AddNumbersFlow()
    result = flow.kickoff({"crewai_trigger_payload": trigger_payload})
    return result


if __name__ == "__main__":
    kickoff()
