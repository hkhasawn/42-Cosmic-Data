from datetime import datetime
from enum import Enum
from typing import List, Self

from pydantic import BaseModel, Field, ValidationError, model_validator


class CrewRanks(str, Enum):
    CADET = "cadet"
    OFFICER = "officer"
    LIEUTENANT = "lieutenant"
    CAPTAIN = "captain"
    COMMANDER = "commander"


class CrewMember(BaseModel):
    member_id: str = Field(min_length=3, max_length=10)
    name: str = Field(min_length=2, max_length=50)
    rank: CrewRanks
    age: int = Field(ge=18, le=80)
    specialization: str = Field(min_length=3, max_length=30)
    years_experience: int = Field(ge=0, le=50)
    is_active: bool = True


class SpaceMission(BaseModel):
    mission_id: str = Field(min_length=5, max_length=15)
    mission_name: str = Field(min_length=3, max_length=100)
    destination: str = Field(min_length=3, max_length=50)
    launch_date: datetime
    duration_days: int = Field(ge=1, le=3650)
    mission_status: str = "planned"
    budget_millions: float = Field(ge=1.0, le=10000.0)
    crew: List[CrewMember] = Field(min_length=1, max_length=12)

    @model_validator(mode="after")
    def validation_rules(self) -> Self:
        if not self.mission_id.startswith("M"):
            raise ValueError("Mission ID must start with 'M'")

        found = False
        for member in self.crew:
            if (
                member.rank == CrewRanks.CAPTAIN
                or member.rank == CrewRanks.COMMANDER
            ):
                found = True
                break

        if not found:
            raise ValueError(
                "Must have at least one Commander or Captain"
            )

        if self.duration_days > 365:
            experienced = 0

            for member in self.crew:
                if member.years_experience >= 5:
                    experienced += 1

        if experienced * 2 < len(self.crew):
            raise ValueError(
                "Long missions (> 365 days) need "
                "50% experienced crew (5+ years)"
                )

        for member in self.crew:
            if not member.is_active:
                raise ValueError("All crew members must be active")

        return self


def main() -> None:
    print("Space Mission Crew Validation")
    print("=========================================")

    try:
        commander = CrewMember(
            member_id="CM1",
            name="Sarah Connor",
            rank=CrewRanks.COMMANDER,
            age=42,
            specialization="Mission Command",
            years_experience=15,
            is_active=True,
        )

        lieutenant = CrewMember(
            member_id="LT1",
            name="John Smith",
            rank=CrewRanks.LIEUTENANT,
            age=35,
            specialization="Navigation",
            years_experience=7,
            is_active=True,
        )

        officer = CrewMember(
            member_id="OF1",
            name="Alice Johnson",
            rank=CrewRanks.OFFICER,
            age=30,
            specialization="Engineering",
            years_experience=6,
            is_active=True,
        )

        mission = SpaceMission(
            mission_id="M2024_MARS",
            mission_name="Mars Colony Establishment",
            destination="Mars",
            launch_date=datetime.now(),
            duration_days=900,
            crew=[commander, lieutenant, officer],
            budget_millions=2500.0,
        )

        print(f"Mission: {mission.mission_name}")
        print(f"ID: {mission.mission_id}")
        print(f"Destination: {mission.destination}")
        print(f"Duration: {mission.duration_days} days")
        print(f"Budget: ${mission.budget_millions}M")
        print(f"Crew size: {len(mission.crew)}")
        print("Crew members:")

        for member in mission.crew:
            print(
                f"- {member.name} ({member.rank.value}) - "
                f"{member.specialization}"
            )

    except ValidationError as error:
        print(error)

    print("=========================================")
    print("Expected validation error:")

    try:
        invalid_member = CrewMember(
            member_id="OF2",
            name="Bob Brown",
            rank=CrewRanks.OFFICER,
            age=28,
            specialization="Engineering",
            years_experience=6,
            is_active=True,
        )

        SpaceMission(
            mission_id="M2024_FAIL",
            mission_name="Failed Mission",
            destination="Moon",
            launch_date=datetime.now(),
            duration_days=30,
            crew=[invalid_member],
            budget_millions=100.0,
        )

    except ValidationError as error:
        print(error.errors()[0]["msg"])


if __name__ == "__main__":
    main()
