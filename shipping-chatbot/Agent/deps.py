from dataclasses import dataclass
from clients.shipping_api import ShippingClient


@dataclass
class ShippingAgentDependencies:
    client: ShippingClient




