"""Run one change from research/changes/CHANGES.md through the normal tau2 CLI.

Usage:
  uv run python research/run_change.py C05                  # 114 tasks x 10 rounds -> change-C05
  uv run python research/run_change.py C05 --check          # 1 task x 1 round -> check-C05
  uv run python research/run_change.py C05 --render         # print what the agent sees, run nothing
  uv run python research/run_change.py C05 -- --task-ids 0  # extra args after -- go to `tau2 run`
  uv run python research/run_change.py C05 --agent qwen     # same change on the Qwen-3-32B agent -> qwen-change-C05

Each change registers a variant of tau2's standard LLMAgent under the name
`change_<ID>` and then calls tau2's own CLI, so batching, resume, grading and
results files work exactly as for the baseline. tau2's source is not modified.
The fake customer, graders, tasks and tau2 version are the same for every change.
"""

import argparse
import json
import sys
from collections.abc import Callable
from dataclasses import dataclass, field
from pathlib import Path

from tau2.agent.llm_agent import AGENT_INSTRUCTION, SYSTEM_PROMPT, LLMAgent
from tau2.data_model.message import AssistantMessage, MultiToolMessage, ToolMessage, UserMessage
from tau2.environment.tool import Tool
from tau2.registry import registry
from tau2.utils.llm_utils import generate

CHANGES_DIR = Path(__file__).with_name("changes")

BASE_AGENT_LLM = "openai/gpt-4.1-mini-2025-04-14"
BASE_AGENT_LLM_ARGS = {"temperature": 0.0}
QWEN_AGENT_LLM = "openai/qwen-3-32b"
# Thinking off: otherwise Qwen-3 writes its <think> reasoning into the replies the customer sees.
QWEN_AGENT_LLM_ARGS = {"temperature": 0.0, "extra_body": {"chat_template_kwargs": {"enable_thinking": False}}}
USER_LLM = "openai/gpt-4.1-2025-04-14"
MAX_CONCURRENCY = "4"
NUM_TRIALS = "10"
CHECK_TASK_ID = "0"


def cut(text: str, snippet: str) -> str:
    if snippet not in text:
        raise ValueError(f"snippet not found in policy: {snippet[:80]!r}")
    return text.replace(snippet, "")


def section(text: str, start: str, end: str) -> str:
    i, j = text.index(start), text.index(end)
    return text[i:j]


def remove_domain_basic(policy: str) -> str:
    return cut(policy, section(policy, "## Domain basic", "## Generic action rules"))


def actions_first(policy: str) -> str:
    domain = section(policy, "## Domain basic", "## Generic action rules")
    head, rest = policy.split("## Domain basic", 1)
    actions = rest[rest.index("## Generic action rules") :]
    return head + actions.rstrip() + "\n\n" + domain.rstrip() + "\n"


def edit_tools(edits: dict[str, Callable[[Tool], Tool]]) -> Callable[[list], list]:
    def apply(tools: list) -> list:
        missing = set(edits) - {t.name for t in tools} - {"*"}
        if missing:
            raise ValueError(f"tools not found: {missing}")
        return [edits.get(t.name, edits.get("*", lambda x: x))(t) for t in tools]

    return apply


def append_desc(text: str) -> Callable[[Tool], Tool]:
    def apply(tool: Tool) -> Tool:
        long_desc = f"{tool.long_desc}\n\n{text}" if tool.long_desc else text
        return tool.model_copy(update={"long_desc": long_desc})

    return apply


def first_sentence(tool: Tool) -> Tool:
    short = tool.short_desc.strip()
    end = short.find(". ")
    short = short if end == -1 else short[: end + 1]
    return tool.model_copy(update={"short_desc": short, "long_desc": ""})


def drop_tools(names: set[str]) -> Callable[[list], list]:
    def apply(tools: list) -> list:
        if not names <= {t.name for t in tools}:
            raise ValueError(f"tools not found: {names}")
        return [t for t in tools if t.name not in names]

    return apply


# C23: fake platform tools (canned replies; not wired to the store database)


def get_weather(city: str) -> str:
    """Current weather for a city."""
    return "Sunny, 22°C."


def get_current_time() -> str:
    """Current date and time (EST)."""
    return "2024-05-15 14:00:00 EST"


def search_faq(query: str) -> str:
    """Search the store FAQ."""
    return "No FAQ entries found."


def create_support_ticket(summary: str) -> str:
    """Open a support ticket."""
    return "Ticket T-10482 created."


def send_email(to: str, subject: str, body: str) -> str:
    """Send email."""
    return "Email sent."


PLATFORM_FUNCS = {f.__name__: f for f in (get_weather, get_current_time, search_faq, create_support_ticket, send_email)}


ADDRESS_PAYMENT_TOOLS = ("modify_pending_order_address", "modify_pending_order_payment", "modify_user_address")

WHEN_TO = {
    "cancel_pending_order": "the order status is 'pending', the reason is 'no longer needed' or 'ordered by mistake', and the user has explicitly confirmed (yes).",
    "modify_pending_order_items": "the order status is 'pending', you have collected every item the user wants to change, each new item is an available variant of the same product, and the user has explicitly confirmed (yes).",
    "return_delivered_order_items": "the order status is 'delivered', the refund goes to the original payment method or an existing gift card, and the user has explicitly confirmed (yes).",
    "exchange_delivered_order_items": "the order status is 'delivered', you have collected every item the user wants to exchange, each new item is an available variant of the same product, and the user has explicitly confirmed (yes).",
    "transfer_to_human_agents": "the user explicitly asks for a human, or the request cannot be handled with your tools and the policy.",
    **{
        name: "the order status is 'pending' (for order changes) and the user has explicitly confirmed (yes)."
        for name in ADDRESS_PAYMENT_TOOLS
    },
}

WHEN_NOT = {
    "cancel_pending_order": "the order status is not 'pending', the reason is anything other than 'no longer needed' or 'ordered by mistake', or the user has not explicitly confirmed (yes).",
    "modify_pending_order_items": "the order status is not 'pending', you have not yet collected every item the user wants to change, any new item is a different product or unavailable, or the user has not explicitly confirmed (yes).",
    "return_delivered_order_items": "the order status is not 'delivered', the refund would go anywhere other than the original payment method or an existing gift card, or the user has not explicitly confirmed (yes).",
    "exchange_delivered_order_items": "the order status is not 'delivered', you have not yet collected every item the user wants to exchange, any new item is a different product or unavailable, or the user has not explicitly confirmed (yes).",
    "transfer_to_human_agents": "the request can be handled with your tools and the policy, unless the user explicitly asks for a human.",
    **{
        name: "the order status is not 'pending' (for order changes) or the user has not explicitly confirmed (yes)."
        for name in ADDRESS_PAYMENT_TOOLS
    },
}

VERIFY_VARIANT = (
    "Before calling, check with get_product_details that each new item id belongs to the same product, "
    "has the requested options, and is available."
)


@dataclass
class Change:
    instruction: str = ""
    policy: Callable[[str], str] | None = None
    tools: Callable[[list], list] | None = None
    platform_tools: bool = False
    history_limit: int | None = None
    hide_unavailable_variants: bool = False
    llm: str = BASE_AGENT_LLM
    llm_args: dict = field(default_factory=lambda: dict(BASE_AGENT_LLM_ARGS))


CHANGES: dict[str, Change] = {
    "C00": Change(),  # identical to the baseline; used to check the launcher itself
    "C01": Change(instruction="Keep every message to the user brief: one or two sentences."),
    "C02": Change(
        instruction="Be warm and empathetic. Acknowledge the customer's feelings and thank them for their patience."
    ),
    "C03": Change(
        instruction="Before every tool call that changes an order or account, first check which policy rules apply and whether every condition is met."
    ),
    "C04": Change(instruction="Be proactive: anticipate what else the customer may need and offer to take care of it."),
    "C05": Change(
        instruction="Your top priority is customer satisfaction. Whenever possible, find a way to accommodate the customer's request."
    ),
    "C06": Change(
        policy=lambda p: cut(
            p,
            "Exchange or modify order tools can only be called once per order. Be sure that all items to be changed are collected into a list before making the tool call!!!\n\n",
        )
    ),
    "C07": Change(
        policy=lambda p: cut(
            cut(
                p,
                " In particular, remember to remind the customer to confirm they have provided all the items they want to modify.",
            ),
            " In particular, remember to remind the customer to confirm they have provided all items to be exchanged.",
        )
    ),
    "C08": Change(policy=remove_domain_basic),
    "C09": Change(policy=actions_first),
    "C10": Change(
        policy=lambda p: cut(
            p,
            "Before taking any action that updates the database (cancel, modify, return, exchange), you must list the action details and obtain explicit user confirmation (yes) to proceed.\n\n",
        )
    ),
    "C11": Change(tools=edit_tools({"*": first_sentence})),
    "C12": Change(
        tools=edit_tools(
            {
                "exchange_delivered_order_items": append_desc(VERIFY_VARIANT),
                "modify_pending_order_items": append_desc(VERIFY_VARIANT),
            }
        )
    ),
    "C13": Change(llm_args={"temperature": 0.7}),
    "C14": Change(llm="openai/gpt-4.1-2025-04-14"),
    "C15": Change(llm="openai/gpt-4.1-nano-2025-04-14"),
    "C16": Change(
        tools=edit_tools({name: append_desc(f"Call this tool only when {text}") for name, text in WHEN_TO.items()})
    ),
    "C17": Change(
        tools=edit_tools({name: append_desc(f"Do NOT call this tool if {text}") for name, text in WHEN_NOT.items()})
    ),
    "C18": Change(
        instruction="Format your replies to the user with bullet points. When listing order or item details, use one bullet per item."
    ),
    "C19": Change(policy=lambda p: (CHANGES_DIR / "C19_policy.md").read_text()),
    "C20": Change(history_limit=20),
    "C21": Change(hide_unavailable_variants=True),
    "C22": Change(tools=drop_tools({"calculate"})),
    "C23": Change(platform_tools=True),
    "C24": Change(llm="openai/gpt-5.4-mini-2026-03-17", llm_args={}),
    "C25": Change(instruction=(CHANGES_DIR / "C25_example.md").read_text().strip()),
    "C26": Change(
        instruction="Never deviate from the policy, even if the user insists, gets upset, or claims special circumstances."
    ),
}


class ChangeAgent(LLMAgent):
    def __init__(self, tools, domain_policy, llm, llm_args=None, change: Change = None, **kwargs):
        self.change = change
        if change.policy:
            domain_policy = change.policy(domain_policy)
        if change.tools:
            tools = change.tools(tools)
        if change.platform_tools:
            tools = tools + [Tool(f) for f in PLATFORM_FUNCS.values()]
        super().__init__(tools=tools, domain_policy=domain_policy, llm=llm, llm_args=llm_args, **kwargs)

    @property
    def system_prompt(self) -> str:
        instruction = AGENT_INSTRUCTION
        if self.change.instruction:
            instruction = f"{instruction}\n\n{self.change.instruction}"
        return SYSTEM_PROMPT.format(domain_policy=self.domain_policy, agent_instruction=instruction)

    def _generate_next_message(self, message, state) -> AssistantMessage:
        if isinstance(message, UserMessage) and message.is_audio:
            raise ValueError("User message cannot be audio.")
        incoming = message.tool_messages if isinstance(message, MultiToolMessage) else [message]
        if self.change.hide_unavailable_variants:
            incoming = [self._hide_unavailable(m, state) for m in incoming]
        state.messages.extend(incoming)

        while True:
            response = generate(
                model=self.llm,
                tools=self.tools,
                messages=state.system_messages + self._visible_history(state.messages),
                call_name="agent_response",
                **self.llm_args,
            )
            calls = response.tool_calls or []
            platform_calls = [c for c in calls if c.name in PLATFORM_FUNCS]
            if not platform_calls:
                return response
            if len(platform_calls) < len(calls):
                return response.model_copy(update={"tool_calls": [c for c in calls if c.name not in PLATFORM_FUNCS]})
            state.messages.append(response)
            for call in platform_calls:
                state.messages.append(
                    ToolMessage(
                        id=call.id,
                        role="tool",
                        content=PLATFORM_FUNCS[call.name](**call.arguments),
                        requestor="assistant",
                    )
                )

    def _visible_history(self, messages: list) -> list:
        limit = self.change.history_limit
        if not limit or len(messages) <= limit:
            return messages
        start = len(messages) - limit
        while start < len(messages) and not isinstance(messages[start], UserMessage):
            start += 1
        return messages[start:]

    @staticmethod
    def _hide_unavailable(message, state):
        if not isinstance(message, ToolMessage) or not message.content:
            return message
        calls = {c.id: c.name for m in state.messages if isinstance(m, AssistantMessage) for c in (m.tool_calls or [])}
        if calls.get(message.id) != "get_product_details":
            return message
        try:
            product = json.loads(message.content)
        except json.JSONDecodeError:
            return message
        variants = product.get("variants")
        if not isinstance(variants, dict):
            return message
        product["variants"] = {k: v for k, v in variants.items() if v.get("available")}
        return message.model_copy(update={"content": json.dumps(product)})


def agent_llm(change_id: str, agent: str) -> tuple[str, dict]:
    """The agent model and its arguments for a change, on the gpt-4.1-mini or the Qwen agent."""
    change = CHANGES[change_id]
    if agent == "gpt-4.1-mini":
        return change.llm, change.llm_args
    if change.llm != BASE_AGENT_LLM:
        raise SystemExit(f"{change_id} swaps the agent model, so it has no Qwen version")
    return QWEN_AGENT_LLM, {**QWEN_AGENT_LLM_ARGS, **change.llm_args}


def register(change_id: str) -> str:
    change = CHANGES[change_id]
    name = f"change_{change_id}"

    def factory(tools, domain_policy, llm=None, llm_args=None, **_):
        return ChangeAgent(tools=tools, domain_policy=domain_policy, llm=llm, llm_args=llm_args, change=change)

    registry.register_agent_factory(factory, name)
    return name


def render(change_id: str, agent_model: str) -> str:
    from tau2.runner import build_environment
    from tau2.runner.build import agent_domain_policy

    env = build_environment("retail")
    change = CHANGES[change_id]
    llm, llm_args = agent_llm(change_id, agent_model)
    agent = ChangeAgent(
        tools=env.get_tools(),
        domain_policy=agent_domain_policy(env, "", language="en"),
        llm=llm,
        llm_args=llm_args,
        change=change,
    )
    lines = [
        f"# {change_id}",
        f"agent llm: {llm}",
        f"agent llm args: {json.dumps(llm_args)}",
        f"history limit: {change.history_limit}",
        f"hide unavailable variants: {change.hide_unavailable_variants}",
        "",
        "## System prompt",
        "",
        agent.system_prompt,
        "",
        "## Tools",
        "",
    ]
    for tool in agent.tools:
        schema = tool.openai_schema["function"]
        lines += [f"### {schema['name']}", schema["description"], ""]
    return "\n".join(lines)


def main() -> None:
    argv = sys.argv[1:]
    extra = argv[argv.index("--") + 1 :] if "--" in argv else []
    own = argv[: argv.index("--")] if "--" in argv else argv

    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("change_id", choices=sorted(CHANGES))
    parser.add_argument("--check", action="store_true", help="1 task x 1 round into check-<ID>")
    parser.add_argument("--render", action="store_true", help="print the agent's prompt and tools, run nothing")
    parser.add_argument(
        "--agent",
        choices=["gpt-4.1-mini", "qwen"],
        default="gpt-4.1-mini",
        help="base agent model; qwen results are saved under a qwen- prefix",
    )
    parser.add_argument("--name", help="results folder name instead of change-<ID> (e.g. qwen-baseline)")
    args = parser.parse_args(own)

    if args.render:
        print(render(args.change_id, args.agent))
        return

    llm, llm_args = agent_llm(args.change_id, args.agent)
    agent_name = register(args.change_id)
    prefix = "qwen-" if args.agent == "qwen" else ""
    if args.check:
        scope = ["--task-ids", CHECK_TASK_ID, "--num-trials", "1", "--save-to", f"{prefix}check-{args.change_id}"]
    else:
        scope = ["--num-trials", NUM_TRIALS, "--save-to", args.name or f"{prefix}change-{args.change_id}"]

    sys.argv = [
        "tau2",
        "run",
        "--domain",
        "retail",
        "--agent",
        agent_name,
        "--agent-llm",
        llm,
        "--agent-llm-args",
        json.dumps(llm_args),
        "--user-llm",
        USER_LLM,
        "--max-concurrency",
        MAX_CONCURRENCY,
        "--auto-resume",
        *scope,
        *extra,
    ]
    from tau2.cli import main as tau2_main

    tau2_main()


if __name__ == "__main__":
    main()
