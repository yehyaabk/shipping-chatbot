from dotenv import load_dotenv

load_dotenv()

from pydantic_ai import Agent
from pydantic_ai.models.groq import GroqModel
from Agent.models import OperationsAnswer
from Agent.deps import ShippingAgentDependencies
from pydantic_ai import RunContext
from clients.shipping_api import ShippingAPIError
import json
from typing import Literal
import asyncio

model = GroqModel("openai/gpt-oss-120b")

def to_json(data: dict) -> str:
    return json.dumps(data, ensure_ascii=False, indent=2)

shipping_agent = Agent(
    model,
    output_type=OperationsAnswer,
    deps_type=ShippingAgentDependencies,
    instructions="You are a helpful assistant for a shipping company.",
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
        return to_json(await ctx.deps.api.get_management_overview())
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