from Agent.agent import shipping_agent  

from Agent.deps import ShippingAgentDependencies
from clients.shipping_api import ShippingClient

deps = ShippingAgentDependencies(client= ShippingClient.from_env())

app = shipping_agent.to_web(deps= deps)