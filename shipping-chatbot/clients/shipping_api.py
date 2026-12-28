import os                                   
from dataclasses import dataclass, field    
from typing import Any                     

import httpx                               


class ShippingAPIError(Exception):
    """Raised when the Shipping API request fails."""


@dataclass
class ShippingClient:
    base_url: str          
    api_key: str           
    timeout: float = 10.0  

    _http: httpx.AsyncClient = field(init=False, repr=False)


    def __post_init__(self) -> None:
        self._http = httpx.AsyncClient(
            base_url=self.base_url,
            headers={"X-API-Key": self.api_key},
            timeout=self.timeout,
        )


    @classmethod
    def from_env(cls) -> "ShippingClient":
        return cls(
            base_url=os.getenv("SHIPPING_API_BASE_URL", "http://127.0.0.1:8000"),
            api_key=os.getenv("SHIPPING_API_KEY", "demo-shipping-key"),
        )


    async def __aenter__(self) -> "ShippingClient":
        return self

    async def __aexit__(self, *exc_info) -> None:
        await self.close()


    async def close(self) -> None:
        await self._http.aclose()


    async def _request(
        self,
        method: str,                               
        path: str,                                 
        params: dict[str, Any] | None = None,      
        json_data: dict[str, Any] | None = None,   
    ) -> dict:
        try:
            response = await self._http.request(
                method=method,
                url=path,
                params=params,
                json=json_data,
            )
            
            response.raise_for_status()
            return response.json()

        
        except httpx.HTTPStatusError as error:
            raise ShippingAPIError(
                f"API returned {error.response.status_code}: {error.response.text}"
            ) from error  
        except httpx.RequestError as error:
            raise ShippingAPIError(f"Could not connect to Shipping API: {error}") from error


    async def _get(self, path: str, params: dict[str, Any] | None = None) -> dict:
        return await self._request(method="GET", path=path, params=params)

    async def _post(self, path: str, json_data: dict[str, Any]) -> dict:
        return await self._request(method="POST", path=path, json_data=json_data)

    async def _patch(self, path: str, json_data: dict[str, Any]) -> dict:
        return await self._request(method="PATCH", path=path, json_data=json_data)


    async def health_check(self) -> dict:
        """Check that the API is running."""
        return await self._get("/health")

    
    async def get_shipments(self, status: str | None = None, branch_name: str | None = None) -> dict:
        """List shipments, optionally filtered by status and/or branch."""
        params = {}

        if status:
            params["status"] = status
        if branch_name:
            params["branch_name"] = branch_name
        return await self._get("/shipments", params=params)

    async def get_delayed_shipments(self) -> dict:
        """List delayed shipments."""
        return await self._get("/shipments/delayed")

    async def get_returned_shipments(self) -> dict:
        """List returned shipments."""
        return await self._get("/shipments/returned")

    async def get_shipment_by_id(self, shipment_id: str) -> dict:
        """Get one shipment by its ID."""
        return await self._get(f"/shipments/{shipment_id}")

    # Shipments - Action endpoints (these CHANGE data: ask an employee
    # to confirm before an agent calls them)
    async def create_shipment(self, shipment_data: dict[str, Any]) -> dict:
        """Create a new shipment."""
        return await self._post(path="/shipments", json_data=shipment_data)

    async def update_shipment(self, shipment_id: str, updates: dict[str, Any]) -> dict:
        """Modify some fields of a shipment."""
        return await self._patch(path=f"/shipments/{shipment_id}", json_data=updates)

    async def change_shipment_status(self, shipment_id: str, status: str) -> dict:
        """Change the status of a shipment."""
        return await self._patch(path=f"/shipments/{shipment_id}/status", json_data={"status": status})

    async def reschedule_shipment(self, shipment_id: str, expected_delivery: str) -> dict:
        """Set a new expected delivery date."""
        return await self._patch(
            path=f"/shipments/{shipment_id}/schedule",
            json_data={"expected_delivery": expected_delivery},
        )

    async def cancel_shipment(self, shipment_id: str, reason: str) -> dict:
        """Cancel a shipment, with a reason."""
        return await self._patch(path=f"/shipments/{shipment_id}/cancel", json_data={"reason": reason})

    # Returns
    async def get_returns(self) -> dict:
        """List returns."""
        return await self._get("/returns")

    # Payments
    async def get_payments_summary(self) -> dict:
        """Get a summary of payments (paid, pending, refunded amounts)."""
        return await self._get("/payments/summary")

    # Branches
    async def get_branches_performance(self) -> dict:
        """Get performance figures for each branch."""
        return await self._get("/branches/performance")

    # Management
    async def get_management_overview(self) -> dict:
        """Get a global overview for managers."""
        return await self._get("/management/overview")



if __name__ == "__main__":
    import asyncio

    async def main() -> None:
        async with ShippingClient.from_env() as client:
            try:
                print(await client.get_delayed_shipments())
            except ShippingAPIError as error:
                print("Problem:", error)

    asyncio.run(main())