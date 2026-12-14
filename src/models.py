"""Data models for the apartment management system.

Every model is a ``pydantic`` model, so the data loaded from JSON files is
validated (types are checked and converted) when an instance is created.
"""

import json
from typing import Dict, List

from pydantic import BaseModel


class Parameters(BaseModel):
    """Configuration parameters for the apartment management system.

    All fields have default values, so ``Parameters()`` can be used directly
    when the program is started from the project root directory.

    Example:
    -------
        >>> parameters = Parameters()
        >>> parameters.apartments_json_path
        'data/apartments.json'
        >>> Parameters(max_transfer_pln=5000.0).max_transfer_pln
        5000.0

    """

    apartments_json_path: str = "data/apartments.json"
    """Path to the JSON file with apartments."""
    tenants_json_path: str = "data/tenants.json"
    """Path to the JSON file with tenants."""
    transfers_json_path: str = "data/transfers.json"
    """Path to the JSON file with money transfers made by tenants."""
    bills_json_path: str = "data/bills.json"
    """Path to the JSON file with bills for apartments."""
    tenants_blacklist_json_path: str = "data/tenants_blacklist.json"
    """Path to the JSON file with blacklisted tenants."""
    apartment_events_json_path: str = "data/apartment_events.json"
    """Path to the JSON file with apartment events (failures, repairs, issues)."""

    max_transfer_pln: float = 4500.0
    """Maximum allowed amount (PLN) of a single incoming transfer."""
    max_refund_pln: float = 2500.0
    """Maximum allowed amount (PLN) of a single refund (negative transfer)."""


class Room(BaseModel):
    """A room model in the apartment.

    Example:
    -------
        >>> room = Room(name="Bigger Room", area_m2=20)
        >>> room.area_m2
        20.0

    """

    name: str
    """Human readable name of the room, e.g. ``"Bigger Room"``."""
    area_m2: float
    """Area of the room in square meters."""


class Apartment(BaseModel):
    """An apartment model containing details about the apartment and its rooms.

    Example:
    -------
        >>> apartment = Apartment(
        ...     key="apart-test",
        ...     name="Test Apartment",
        ...     location="Test Street 1",
        ...     area_m2=50,
        ...     rooms={"room-1": {"name": "Living Room", "area_m2": 30}},
        ... )
        >>> apartment.rooms["room-1"].name
        'Living Room'

    """

    key: str
    """Unique identifier of the apartment, e.g. ``"apart-polanka"``."""
    name: str
    """Human readable name of the apartment."""
    location: str
    """Address of the apartment."""
    area_m2: float
    """Total area of the apartment in square meters."""
    rooms: Dict[str, Room]
    """Rooms in the apartment, indexed by the room key (e.g. ``"room-bigger"``)."""

    @staticmethod
    def from_json_file(file_path: str) -> Dict[str, "Apartment"]:
        """Load apartments from a JSON file and return a dictionary of Apartment instances.

        Args:
        ----
            file_path (str): Path to the JSON file. The file must contain an object
                that maps apartment keys to apartment data.

        Returns:
        -------
            Dict[str, Apartment]: Apartments indexed by their key.

        Raises:
        ------
            AssertionError: If the JSON file does not contain a dictionary.
            pydantic.ValidationError: If the data of any apartment is invalid.

        Example:
        -------
            >>> apartments = Apartment.from_json_file("data/apartments.json")
            >>> list(apartments)
            ['apart-polanka']
            >>> apartments["apart-polanka"].name
            'Polanka'

        """
        data = None
        with open(file_path, "r", encoding="utf-8") as file:
            data = json.load(file)
        assert isinstance(data, dict), "Expected a dictionary of apartments"
        return {key: Apartment(**apartment) for key, apartment in data.items()}


class Tenant(BaseModel):
    """A tenant model in the apartment management system.

    Example:
    -------
        >>> tenant = Tenant(
        ...     name="Jan Kowalski",
        ...     apartment="apart-test",
        ...     room="room-1",
        ...     rent_pln=1500.0,
        ...     deposit_pln=3000.0,
        ...     date_agreement_from="2025-01-01",
        ...     date_agreement_to="2025-12-31",
        ... )
        >>> tenant.rent_pln
        1500.0

    """

    name: str
    """Full name of the tenant."""
    apartment: str
    """Key of the rented apartment (see `Apartment.key`)."""
    room: str
    """Key of the rented room in the apartment (a key of `Apartment.rooms`)."""
    rent_pln: float
    """Monthly rent in PLN."""
    deposit_pln: float
    """Deposit the tenant has to pay, in PLN."""
    date_agreement_from: str
    """Start date of the rental agreement in ``YYYY-MM-DD`` format."""
    date_agreement_to: str
    """End date of the rental agreement in ``YYYY-MM-DD`` format."""

    @staticmethod
    def from_json_file(file_path: str) -> Dict[str, "Tenant"]:
        """Load tenants from a JSON file and return a dictionary of Tenant instances.

        Args:
        ----
            file_path (str): Path to the JSON file. The file must contain an object
                that maps tenant keys (e.g. ``"tenant-1"``) to tenant data.

        Returns:
        -------
            Dict[str, Tenant]: Tenants indexed by their key.

        Raises:
        ------
            AssertionError: If the JSON file does not contain a dictionary.
            pydantic.ValidationError: If the data of any tenant is invalid.

        Example:
        -------
            >>> tenants = Tenant.from_json_file("data/tenants.json")
            >>> tenants["tenant-1"].name
            'Jan Nowak'

        """
        data = None
        with open(file_path, "r", encoding="utf-8") as file:
            data = json.load(file)
        assert isinstance(data, dict), "Expected a dictionary of tenants"
        return {key: Tenant(**tenant) for key, tenant in data.items()}


class TenantBlacklistEntry(BaseModel):
    """A blacklist entry for a tenant in the apartment management system.

    Example:
    -------
        >>> entry = TenantBlacklistEntry(tenant="Jan Nowak", reason="unpaid rent")
        >>> entry.reason
        'unpaid rent'

    """

    tenant: str
    """Full name of the blacklisted tenant."""
    reason: str
    """Reason why the tenant was added to the blacklist."""

    @staticmethod
    def from_json_file(file_path: str) -> List["TenantBlacklistEntry"]:
        """Load tenant blacklist entries from a JSON file.

        Args:
        ----
            file_path (str): Path to the JSON file. The file must contain a list
                of blacklist entries.

        Returns:
        -------
            List[TenantBlacklistEntry]: Loaded blacklist entries.

        Raises:
        ------
            AssertionError: If the JSON file does not contain a list.
            pydantic.ValidationError: If any entry is invalid.

        Example:
        -------
            >>> entries = TenantBlacklistEntry.from_json_file("data/tenants_blacklist.json")
            >>> entries[0].tenant
            'Jan Nowak'

        """
        data = None
        with open(file_path, "r", encoding="utf-8") as file:
            data = json.load(file)
        assert isinstance(data, list), "Expected a list of blacklist entries"
        return [TenantBlacklistEntry(**entry) for entry in data]


class Transfer(BaseModel):
    """A transfer model representing a financial transaction in the apartment management system.

    Example:
    -------
        >>> transfer = Transfer(
        ...     amount_pln=2500,
        ...     date="2025-01-04",
        ...     settlement_year=2025,
        ...     settlement_month=1,
        ...     tenant="tenant-1",
        ... )
        >>> transfer.amount_pln
        2500.0

    """

    amount_pln: float
    """Amount of the transfer in PLN. A negative value means a refund."""
    date: str
    """Date of the transfer in ``YYYY-MM-DD`` format."""
    settlement_year: int | None
    """Year the transfer is settled for, or ``None`` if not assigned."""
    settlement_month: int | None
    """Month (1-12) the transfer is settled for, or ``None`` if not assigned."""
    tenant: str
    """Key of the tenant who made the transfer (e.g. ``"tenant-1"``)."""
    type: str | None = None
    """Optional type of the transfer, e.g. ``"deposit"``."""

    @staticmethod
    def from_json_file(file_path: str) -> List["Transfer"]:
        """Load transfers from a JSON file and return a list of Transfer instances.

        Args:
        ----
            file_path (str): Path to the JSON file. The file must contain a list
                of transfers.

        Returns:
        -------
            List[Transfer]: Loaded transfers.

        Raises:
        ------
            AssertionError: If the JSON file does not contain a list.
            pydantic.ValidationError: If any transfer is invalid.

        Example:
        -------
            >>> transfers = Transfer.from_json_file("data/transfers.json")
            >>> len(transfers)
            3
            >>> transfers[0].amount_pln
            2500.0

        """
        data = None
        with open(file_path, "r", encoding="utf-8") as file:
            data = json.load(file)
        assert isinstance(data, list), "Expected a list of transfers"
        return [Transfer(**transfer) for transfer in data]


class Bill(BaseModel):
    """A bill model representing a financial obligation in the apartment management system.

    Example:
    -------
        >>> bill = Bill(
        ...     amount_pln=150.0,
        ...     date_due="2025-02-12",
        ...     apartment="apart-polanka",
        ...     settlement_year=2025,
        ...     settlement_month=1,
        ...     type="electricity",
        ... )
        >>> bill.type
        'electricity'

    """

    amount_pln: float
    """Amount of the bill in PLN."""
    date_due: str
    """Payment due date in ``YYYY-MM-DD`` format."""
    apartment: str
    """Key of the apartment the bill belongs to."""
    settlement_year: int
    """Year the bill is settled for."""
    settlement_month: int
    """Month (1-12) the bill is settled for."""
    type: str
    """Type of the bill, e.g. ``"rent"``, ``"electricity"``, ``"water"``."""

    @staticmethod
    def from_json_file(file_path: str) -> List["Bill"]:
        """Load bills from a JSON file and return a list of Bill instances.

        Args:
        ----
            file_path (str): Path to the JSON file. The file must contain a list
                of bills.

        Returns:
        -------
            List[Bill]: Loaded bills.

        Raises:
        ------
            AssertionError: If the JSON file does not contain a list.
            pydantic.ValidationError: If any bill is invalid.

        Example:
        -------
            >>> bills = Bill.from_json_file("data/bills.json")
            >>> len(bills)
            3
            >>> bills[0].type
            'rent'

        """
        data = None
        with open(file_path, "r", encoding="utf-8") as file:
            data = json.load(file)
        assert isinstance(data, list), "Expected a list of bills"
        return [Bill(**bill) for bill in data]


class ApartmentSettlement(BaseModel):
    """An apartment settlement model.

    Represents the financial summary for an apartment in a given month and year.
    Usually created by `src.manager.Manager.get_settlement`.

    Example:
    -------
        >>> settlement = ApartmentSettlement(
        ...     key="apart-polanka-2025-1",
        ...     apartment="apart-polanka",
        ...     month=1,
        ...     year=2025,
        ...     total_due_pln=910.0,
        ... )
        >>> settlement.balance_pln
        0.0

    """

    key: str
    """Unique identifier of the settlement in ``<apartment>-<year>-<month>`` format."""
    apartment: str
    """Key of the settled apartment."""
    month: int
    """Settled month (1-12)."""
    year: int
    """Settled year."""
    total_due_pln: float
    """Sum of all bills for the apartment in the settled period, in PLN."""
    total_transfers_pln: float = 0.0
    """Sum of transfers received for the settled period, in PLN."""
    balance_pln: float = 0.0
    """Difference between received transfers and the amount due, in PLN."""


class TenantSettlement(BaseModel):
    """A tenant settlement model.

    Represents the financial summary for a tenant in a given month and year.
    Usually created by `src.manager.Manager.create_tenants_settlements`.

    Example:
    -------
        >>> settlement = TenantSettlement(
        ...     tenant="Jan Nowak",
        ...     apartment_settlement="apart-polanka-2025-1",
        ...     month=1,
        ...     year=2025,
        ...     total_due_pln=303.33,
        ... )
        >>> settlement.tenant
        'Jan Nowak'

    """

    tenant: str
    """Full name of the tenant."""
    apartment_settlement: str
    """Key of the related `ApartmentSettlement`."""
    month: int
    """Settled month (1-12)."""
    year: int
    """Settled year."""
    total_due_pln: float
    """Tenant's share of the apartment bills, in PLN."""
    total_transfers_pln: float = 0.0
    """Sum of transfers made by the tenant for the settled period, in PLN."""
    balance_pln: float = 0.0
    """Difference between the tenant's transfers and the amount due, in PLN."""


class ApartmentEvent(BaseModel):
    """An apartment event model representing an event or issue related to an apartment.

    Example:
    -------
        >>> event = ApartmentEvent(
        ...     date="2024-06-01",
        ...     apartment="apart-polanka",
        ...     description="Light bulb replacement",
        ... )
        >>> event.solved
        False

    """

    date: str
    """Date of the event in ``YYYY-MM-DD`` format."""
    apartment: str
    """Key of the apartment the event concerns."""
    amount_pln: float | None = None
    """Cost of the event in PLN, or ``None`` if unknown."""
    tenant: str | None = None
    """Key of the tenant related to the event, or ``None`` if not related."""
    description: str
    """Description of the event."""
    solved: bool = False
    """Whether the event (issue) has already been solved."""

    @staticmethod
    def from_json_file(file_path: str) -> List["ApartmentEvent"]:
        """Load apartment events from a JSON file.

        Args:
        ----
            file_path (str): Path to the JSON file. The file must contain a list
                of apartment events.

        Returns:
        -------
            List[ApartmentEvent]: Loaded apartment events.

        Raises:
        ------
            AssertionError: If the JSON file does not contain a list.
            pydantic.ValidationError: If any event is invalid.

        Example:
        -------
            >>> events = ApartmentEvent.from_json_file("data/apartment_events.json")
            >>> len(events)
            3
            >>> events[0].description
            'Wymiana żarówki w salonie'

        """
        data = None
        with open(file_path, "r", encoding="utf-8") as file:
            data = json.load(file)
        assert isinstance(data, list), "Expected a list of apartment events"
        return [ApartmentEvent(**event) for event in data]
