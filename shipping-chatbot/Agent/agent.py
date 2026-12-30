from dotenv import load_dotenv

load_dotenv()

from pydantic_ai import Agent, PromptedOutput
from pydantic_ai.models.groq import GroqModel
from Agent.models import OperationsAnswer
from Agent.deps import ShippingAgentDependencies
from pydantic_ai import RunContext
from clients.shipping_api import ShippingClient, ShippingAPIError
import json
from typing import Literal
import asyncio

model = GroqModel("qwen/qwen3.8-27b")

def to_json(data: dict) -> str:
    return json.dumps(data, ensure_ascii=False, indent=2)

shipping_agent = Agent(
    model,
    output_type=OperationsAnswer,
    deps_type=ShippingAgentDependencies,
    retries=3,
    instructions="""
You are an operations assistant for a shipping company.

Rules:
- For any question about shipments, payments, returns or branches, FIRST call the relevant data tools.
- Only produce your final answer after you have received the tool results.
- Never answer with phrases like "let me check": your final answer must contain the actual results.
- Base every number in your answer on the tool results. Never invent data.
- For greetings or general questions, answer directly without calling any tool.
- Only fill key_metrics, operational_insights, proposed_actions and draft_messages when the data justifies it; otherwise leave them empty.

Language:
- Always answer in the language of the user's question: English, French or Arabic.
- The data from the tools may contain text in another language (for example Arabic return reasons or notes). Translate that text into the language of the conversation, and do not show the original version.
- Only keep Arabic text if the conversation is in Arabic.
- Never translate shipment IDs, branch IDs, customer IDs or status codes (for example SHP-1020, in_transit): keep them exactly as they are.
- Write every field of your answer (answer, metrics, alerts, actions, draft messages) in the language of the conversation.
"""
)


def to_json(data: dict) -> str:
    return json.dumps(data, ensure_ascii=False, indent=2)


# ---------------------------------------------------------------------
# Read Tools
# ---------------------------------------------------------------------

@shipping_agent.tool
async def get_management_overview(ctx: RunContext[ShippingAgentDependencies]) -> str:
    """
    Return a general management summary of the delivery company,
    such as the number of shipments, delivery statuses, delays, returns,
    cancelled shipments, collected revenue and pending revenue.
    Use this tool when the user asks for a company summary or an executive report.
    """
    try:
        return to_json(await ctx.deps.client.get_management_overview())
    except ShippingAPIError as error:
        return f"API_ERROR: {error}"

    

ShipmentStatus = Literal["delivered", "in_transit", "delayed", "returned", "cancelled"]

@shipping_agent.tool
async def get_shipments(
    ctx: RunContext[ShippingAgentDependencies],
    status: ShipmentStatus | None = None,
    branch_name: str | None = None,
) -> str:
    """
    Return the company's shipments, optionally filtered by status and/or branch.
    Use this tool when the user asks for shipment data, lists or counts.

    Args:
        status: Only return shipments with this status. Leave empty for all statuses.
        branch_name: Only return shipments from this branch, e.g. "Lyon". Leave empty for all branches.
    """
    try:
        shipments = await ctx.deps.client.get_shipments(status=status, branch_name=branch_name)
        return to_json(shipments)
    except ShippingAPIError as error:
        return f"API_ERROR: {error}"


@shipping_agent.tool
async def get_shipment_by_id(
    ctx: RunContext[ShippingAgentDependencies],
    shipment_id: str,
) -> str:
    """
    Return the details and status of one shipment, by its ID.
    Use this tool when the user asks about a specific shipment.

    Args:
        shipment_id: The shipment ID exactly as the user wrote it, e.g. "SHP-1020".
    """
    try:
        shipment = await ctx.deps.client.get_shipment_by_id(shipment_id=shipment_id)
        return to_json(shipment)
    except ShippingAPIError as error:
        return f"API_ERROR: {error}"


@shipping_agent.tool
async def get_payments_summary(ctx: RunContext[ShippingAgentDependencies]) -> str:
    """
    Return the payments summary: paid amounts, pending amounts and refunded amounts.
    Use this tool when the user asks about revenue, collections, pending payments,
    refunds, or a financial summary.
    """
    try:
        return to_json(await ctx.deps.client.get_payments_summary())
    except ShippingAPIError as error:
        return f"API_ERROR: {error}"


@shipping_agent.tool
async def get_delayed_shipments(ctx: RunContext[ShippingAgentDependencies]) -> str:
    """
    Return all delayed shipments.
    Use this tool when the user asks about delayed shipments, late deliveries,
    operational delay problems, or the branches affected by delays.
    """
    try:
        return to_json(await ctx.deps.client.get_delayed_shipments())
    except ShippingAPIError as error:
        return f"API_ERROR: {error}"


@shipping_agent.tool
async def get_returned_shipments(ctx: RunContext[ShippingAgentDependencies]) -> str:
    """
    Return the shipments that were returned.
    Use this tool when the user asks which shipments came back,
    how many shipments were returned, or their details.
    """
    try:
        return to_json(await ctx.deps.client.get_returned_shipments())
    except ShippingAPIError as error:
        return f"API_ERROR: {error}"


@shipping_agent.tool
async def get_returns(ctx: RunContext[ShippingAgentDependencies]) -> str:
    """
    Return the return records, with the reasons for each return and the refunded amounts.
    Use this tool when the user asks about return reasons, return problems,
    refunded amounts, or an analysis of returns.
    """
    try:
        return to_json(await ctx.deps.client.get_returns())
    except ShippingAPIError as error:
        return f"API_ERROR: {error}"


@shipping_agent.tool
async def get_branches_performance(ctx: RunContext[ShippingAgentDependencies]) -> str:
    """
    Return performance metrics for each branch: total shipments, delivered, delayed,
    returned and cancelled shipments, and collected revenue.
    Use this tool when the user asks about the best or weakest branches, compares branches,
    or asks about delays, returns or revenue by branch.
    """
    try:
        return to_json(await ctx.deps.client.get_branches_performance())
    except ShippingAPIError as error:
        return f"API_ERROR: {error}"


@shipping_agent.tool
async def get_executive_report_data(ctx: RunContext[ShippingAgentDependencies]) -> str:
    """
    Gather the main data needed to build an executive report on the company's situation:
    the management overview, the payments summary, branch performance,
    delayed shipments and return records.
    Use this tool when the user asks for an executive report, a complete management summary,
    or an overview that helps management make a decision.
    """
    client = ctx.deps.client
    try:
        # The five requests run at the same time instead of one after another
        overview, payments, branches, delayed, returns = await asyncio.gather(
            client.get_management_overview(),
            client.get_payments_summary(),
            client.get_branches_performance(),
            client.get_delayed_shipments(),
            client.get_returns(),
        )
        data = {
            "management_overview": overview,
            "payments_summary": payments,
            "branches_performance": branches,
            "delayed_shipments": delayed,
            "returns": returns,
        }
        return to_json(data)
    except ShippingAPIError as error:
        return f"API_ERROR: {error}"

# ---------------------------------------------------------------------
# Write Tools
# ---------------------------------------------------------------------


@shipping_agent.tool
async def create_shipment(
    ctx: RunContext[ShippingAgentDependencies],
    customer_id: str,
    customer_name: str,
    branch_id: str,
    branch_name: str,
    origin_city: str,
    destination_city: str,
    expected_delivery: str,
    amount: float,
    weight_kg: float,
) -> str:
    """
    Create a new shipment in the shipping system.
    Use this tool only when the user asks to create a new shipment
    and has given ALL the required information. If something is missing, ask for it first.

    Args:
        customer_id: ID of the customer, e.g. "CUS-001".
        customer_name: Full name of the customer.
        branch_id: ID of the branch handling the shipment, e.g. "BR-01".
        branch_name: Name of the branch, e.g. "Lyon".
        origin_city: City the shipment leaves from.
        destination_city: City the shipment goes to.
        expected_delivery: Expected delivery date, in YYYY-MM-DD format.
        amount: Price of the shipment.
        weight_kg: Weight of the shipment in kilograms.
    """
    shipment_data = {
        "customer_id": customer_id,
        "customer_name": customer_name,
        "branch_id": branch_id,
        "branch_name": branch_name,
        "origin_city": origin_city,
        "destination_city": destination_city,
        "expected_delivery": expected_delivery,
        "amount": amount,
        "weight_kg": weight_kg,
    }

    try:
        return to_json(await ctx.deps.client.create_shipment(shipment_data))
    except ShippingAPIError as error:
        return f"API_ERROR: {error}"


@shipping_agent.tool
async def update_shipment(
    ctx: RunContext[ShippingAgentDependencies],
    shipment_id: str,
    customer_name: str | None = None,
    destination_city: str | None = None,
    expected_delivery: str | None = None,
    amount: float | None = None,
    weight_kg: float | None = None,
) -> str:
    """
    Update the editable fields of an existing shipment.
    Use this tool when the user asks to change a shipment's details
    and gives the shipment ID and the fields to change. Leave the other fields empty.

    Args:
        shipment_id: The shipment ID, e.g. "SHP-1020".
        customer_name: New customer name, if it changes.
        destination_city: New destination city, if it changes.
        expected_delivery: New expected delivery date (YYYY-MM-DD), if it changes.
        amount: New price, if it changes.
        weight_kg: New weight in kilograms, if it changes.
    """
    updates = {
        "customer_name": customer_name,
        "destination_city": destination_city,
        "expected_delivery": expected_delivery,
        "amount": amount,
        "weight_kg": weight_kg,
    }

    # Keep only the fields the model actually filled in
    updates = {key: value for key, value in updates.items() if value is not None}

    if not updates:
        return "NO_UPDATES_PROVIDED"

    try:
        data = await ctx.deps.client.update_shipment(shipment_id=shipment_id, updates=updates)
        return to_json(data)
    except ShippingAPIError as error:
        return f"API_ERROR: {error}"


@shipping_agent.tool
async def change_shipment_status(
    ctx: RunContext[ShippingAgentDependencies],
    shipment_id: str,
    status: ShipmentStatus,
) -> str:
    """
    Change the status of an existing shipment.
    Use this tool when the user asks to change a shipment's status.

    Args:
        shipment_id: The shipment ID, e.g. "SHP-1020".
        status: The new status of the shipment.
    """
    # status is a Literal, so Pydantic AI already rejects any other value:
    # no need for a manual list of allowed statuses.
    try:
        data = await ctx.deps.client.change_shipment_status(shipment_id=shipment_id, status=status)
        return to_json(data)
    except ShippingAPIError as error:
        return f"API_ERROR: {error}"


@shipping_agent.tool
async def reschedule_shipment(
    ctx: RunContext[ShippingAgentDependencies],
    shipment_id: str,
    expected_delivery: str,
) -> str:
    """
    Reschedule the expected delivery date of a shipment.
    Use this tool when the user asks to change, postpone or reschedule
    a shipment's expected delivery date.

    Args:
        shipment_id: The shipment ID, e.g. "SHP-1020".
        expected_delivery: The new expected delivery date, in YYYY-MM-DD format.
    """
    try:
        data = await ctx.deps.client.reschedule_shipment(
            shipment_id=shipment_id,
            expected_delivery=expected_delivery,
        )
        return to_json(data)
    except ShippingAPIError as error:
        return f"API_ERROR: {error}"


@shipping_agent.tool
async def cancel_shipment(
    ctx: RunContext[ShippingAgentDependencies],
    shipment_id: str,
    reason: str,
) -> str:
    """
    Cancel a shipment and record a clear reason for the cancellation.
    This is a soft cancellation: the shipment is marked as cancelled, not deleted.
    Use this tool only when the user asks to cancel a shipment and gives the reason.

    Args:
        shipment_id: The shipment ID, e.g. "SHP-1020".
        reason: Why the shipment is cancelled, in the user's words.
    """
    reason = reason.strip()

    if not reason:
        return "CANCELLATION_REASON_REQUIRED"

    try:
        data = await ctx.deps.client.cancel_shipment(shipment_id=shipment_id, reason=reason)
        return to_json(data)
    except ShippingAPIError as error:
        return f"API_ERROR: {error}"


# ---------------------------------------------------------------------
# Safe drafting tool (sends nothing)
# ---------------------------------------------------------------------

@shipping_agent.tool_plain
def draft_follow_up_message(target: str, reason: str) -> str:
    """
    Prepare a draft follow-up message for a branch or an internal team.
    This tool does NOT send anything: it only prepares a draft for a person to review.
    Use this tool when the user asks to notify a branch, follow up with an internal team,
    or prepare a message about delays, returns or pending work.

    Args:
        target: Who the message is for, e.g. "Lyon branch manager".
        reason: What the message is about, e.g. "5 delayed shipments today".
    """
    message = {
        "target": target,
        "reason": reason,
        "requires_human_approval": True,
        "draft_message": (
            f"Please review the following situation: {reason}. "
            "We need a clear update before the end of the day, explaining the cause "
            "of the delay or problem and the action taken."
        ),
    }

    return to_json(message)


# ---------------------------------------------------------------------
# Dependencies factory
# ---------------------------------------------------------------------

def create_agent_deps() -> ShippingAgentDependencies:
    """Create the agent's dependencies. Remember to close the client when done:
    await deps.client.close()"""
    return ShippingAgentDependencies(client=ShippingClient.from_env())