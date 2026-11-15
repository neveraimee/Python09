#enum is data type used in programming to define a fixed set of named constants or choices
from enum import Enum
from datetime import datetime
from pydantic import BaseModel, Field, ValidationError

#Define Enum

class ContactType(str, Enum):
    radio = "radio"
    visual = "visual"
    physical = "physical"
    telepathic = "telepathic"


class AlienContact(BaseModel):
    contact_id: str = Field(min_len=5, max_len=15)
    timestamp: datetime
    location: str = Field(min_len=3, max_len=100)
    contact_type: ContactType
    signal_strength: float = Field(ge=0.0, le=10.0)
    duration_minutes: int = Field(ge=1, le=1440)
    witness_count: int = Field(ge=1, le=100)
    message_received: str | None = Field(default=None, max_len=500)
    is_verified: bool = False


    @model_validator(mode='after')
    def validate_contact(self) -> "AlienContact":
        if not self.contact_id.startswith("AC"):
            raise ValueError('Contact ID must start with "AC"')

        if self.contact_type == ContactType.physical and not self.is_verified: 
            raise ValueError("Physical contact reports must be verified")

        if self.contact_type ==  ContactType.telepathic and self.witness_count < 3:
            raise ValueError("Telepathic contact requires at least 3 witnesses")

        if self.signal_strength > 7.0 and not self.message_received:
            raise ValueError("Strong signals (>7.0) must include a received mesaage")

        return self




def main():
    print("Alien Contact Log Validation")
    print("======================================")
    try:
        contact = AlienContact(
            contact_id="AC_2024_001"
            contact_type="radio"
            location="Area 51, Nevada"
            signal_strength=8.5
            duration_minute=45
            witness_count=5
            message_received="Greetings from Zeta Reticuli")
        
        print("Valid contact report:")
        print(f"ID: {contact.contact_id}")
        print(f"Type: {contact.contact_type}")
        print(f"Location: {contact.location}")
        print(f"Signal: {contact.signal_strength}/10")
        print(f"Duration: {contact.duration_minutes} minutes")
        print(f"Witnesses: {contact.witness_count}")
        print(f"Message: '{contact.message_received}'")

    except ValidationError as e:
            print(f"Unexpected error: {e}")

    print("======================================")
    try:
        contact = AlienContact(
                contact_id="AC_2024_001"
                contact_type="radio"
                location="Area 51, Nevada"
                signal_strength=8.5
                duration_minute=45
                witness_count=1
                message_received="Greetings from Zeta Reticuli"  
            )
    except ValidationError as e:
        print(f"{e}")
    
        







