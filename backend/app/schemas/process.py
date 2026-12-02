from decimal import Decimal
from pydantic import BaseModel, Field, ConfigDict

class ProcessCreate(BaseModel):
    title: str = Field(min_length=3, max_length=160)
    description: str = Field(default="", max_length=4000)
    budget: Decimal = Field(gt=0, max_digits=16, decimal_places=2)
    currency: str = Field(default="EUR", pattern=r"^[A-Z]{3}$")

class ProcessRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: str
    title: str
    description: str
    budget: Decimal
    currency: str
    status: str

class ProjectCreate(BaseModel):
    title: str = Field(min_length=3, max_length=160)
    description: str = Field(default="", max_length=4000)
    cost: Decimal = Field(gt=0, max_digits=16, decimal_places=2)

class ProjectRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: str
    process_id: str
    title: str
    description: str
    cost: Decimal

class BallotCreate(BaseModel):
    # Test-only pseudonymous identifier; not identity verification.
    voter_key: str = Field(min_length=8, max_length=128)
    approved_project_ids: list[str] = Field(min_length=1, max_length=500)
