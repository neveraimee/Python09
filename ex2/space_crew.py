from enum import Enum
from datetime import datetime
from pydantic import BaseModel, Field, ValidationError, model_validator


class Rank(str, Enum):
    cadet = "cadet"
    officer = "officer"
    lieutenant = "lieutenant"
    captain = "captain"
    commander = "commander"


class CrewMember(BaseModel):
    member_id: str = Field(min_length=3, max_length=10)
    name: str = Field(min_length=2, max_length=50)
    rank: Rank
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
    crew: list[CrewMember] = Field(min_length=1, max_length=12)
    mission_status: str = "planned"
    budget_millions: float = Field(ge=1.0, le=10000.0)

    @model_validator(mode="after")
    def mission_validation_rules(self) -> "SpaceMission":
        if not self.mission_id.startswith("M"):
            raise ValueError('Mission ID must start with "M"')

        has_leader = any(member.rank in (Rank.commander, Rank.captain)
                         for member in self.crew)
        if not has_leader:
            raise ValueError("Mission must have at least "
                             "one Commander or Captain")

        if self.duration_days > 365:
            amount_experience = sum(1 for member in self.crew
                                    if member.years_experience >= 5)
            required_experience = len(self.crew) / 2
            if amount_experience < required_experience:
                raise ValueError("Long missions (> 365 days) need 50% "
                                 "experienced crew (5+ years)")

        if not all(member.is_active for member in self.crew):
            raise ValueError("All crew members must be active")

        return self


def main() -> None:
    print("Space Mission Crew Validation")
    print("=========================================")
    try:
        mission = SpaceMission(
            mission_name="Mars Colony Establishment",
            mission_id="M2024_MARS",
            destination="Mars",
            launch_date=datetime(2030, 3, 1),
            duration_days=900,
            budget_millions=2500.0,
            crew=[
                CrewMember(member_id="C001", name="Sarah Connor",
                           rank=Rank.commander, age=41,
                           specialization="Mission Command",
                           years_experience=10),
                CrewMember(member_id="C002", name="John Smith",
                           rank=Rank.lieutenant, age=32,
                           specialization="Navigation", years_experience=5),
                CrewMember(member_id="C003", name="Alice Johnson",
                           rank=Rank.officer, age=29,
                           specialization="Engineering", years_experience=4)
            ]
        )
        print("Valid mission created:")
        print(f"Mission: {mission.mission_name}")
        print(f"ID: {mission.mission_id}")
        print(f"Destination: {mission.destination}")
        print(f"Duration: {mission.duration_days} days")
        print(f"Budget: ${mission.budget_millions}M")
        print(f"Crew size: {len(mission.crew)}")
        print("Crew members:")
        for member in mission.crew:
            print(f"- {member.name} ({member.rank.value}) "
                  f"- {member.specialization}")

    except ValidationError as e:
        print(f"Unexpected error: {e.errors()[0]['msg']}")

    print()
    print("=========================================")
    print("Expected validation error:")
    try:
        SpaceMission(
            mission_name="Invalid mission",
            mission_id="M2024_INVALID",
            destination="Mars",
            launch_date=datetime(2030, 3, 1),
            duration_days=30,
            budget_millions=25.0,
            crew=[
                    CrewMember(member_id="C019", name="John Pork",
                               rank=Rank.cadet, age=35,
                               specialization="Trainee", years_experience=1)
                ]
        )
    except ValidationError as e:
        print(f"{e.errors()[0]['msg'].removeprefix("Value error, ")}")


if __name__ == "__main__":
    main()
