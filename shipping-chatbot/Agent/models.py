from typing import Literal

from pydantic import BaseModel, Field


class KeyMetric(BaseModel):
    name: str = Field(description="Name of the operational metric")
    value: str = Field(description="Value of the metric")
    meaning: str = Field(description="What this value means for management")


class OperationalInsight(BaseModel):
    title: str = Field(description="Title of the operational alert")
    severity: Literal["low", "medium", "high"] = Field(description="How important the alert is")
    evidence: str = Field(description="Evidence from the data")
    possible_cause: str = Field(description="Possible cause of the problem")
    recommended_action: str = Field(description="Recommended action")


class ProposedAction(BaseModel):
    action_type: Literal[
        "follow_up",
        "message_draft",
        "branch_review",
        "shipment_check",
        "no_action",
    ] = Field(description="Type of the proposed action")
    description: str = Field(description="Description of the proposed action")
    requires_human_approval: bool = Field(default=True, description="Does the action need human approval?")


class DraftMessage(BaseModel):
    target: str = Field(description="Who the message is for")
    reason: str = Field(description="Reason for the message or follow-up")
    message: str = Field(description="Text of the proposed message")
    requires_human_approval: bool = Field(default=True, description="Does the message need human review before sending?")


class OperationsAnswer(BaseModel):
    answer: str = Field(description="Short final answer for the user")
    used_data_sources: list[str] = Field(default_factory=list, description="Data sources or API endpoints the agent relied on")
    key_metrics: list[KeyMetric] = Field(default_factory=list, description="Main operational metrics extracted from the data")
    operational_insights: list[OperationalInsight] = Field(default_factory=list, description="Operational alerts inferred from the data")
    proposed_actions: list[ProposedAction] = Field(default_factory=list, description="Safe proposed actions for human review")
    draft_messages: list[DraftMessage] = Field(default_factory=list, description="Draft messages ready for human review before sending")