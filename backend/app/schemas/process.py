from decimal import Decimal
from typing import Literal
from pydantic import BaseModel, Field, ConfigDict, field_validator

ProjectCategory = Literal["education", "mobility", "social", "environment", "culture", "health", "housing", "digital", "public_space", "other"]
ProjectSizeClass = Literal["small", "medium", "large"]

class ProcessCreate(BaseModel):
    title: str = Field(min_length=3, max_length=160)
    description: str = Field(default="", max_length=4000)
    budget: Decimal = Field(gt=0, max_digits=16, decimal_places=2)
    currency: str = Field(default="EUR", pattern=r"^[A-Z]{3}$")

    @field_validator("budget")
    @classmethod
    def budget_uses_whole_currency_units(cls, value: Decimal) -> Decimal:
        if value != value.to_integral_value():
            raise ValueError("Budget must use whole currency units for MES+ADD1U")
        return value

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
    category: ProjectCategory = "other"
    size_class: ProjectSizeClass = "medium"

    @field_validator("title")
    @classmethod
    def title_must_contain_text(cls, value: str) -> str:
        value = value.strip()
        if len(value) < 3:
            raise ValueError("Project title must contain at least 3 non-whitespace characters")
        return value

    @field_validator("cost")
    @classmethod
    def cost_uses_whole_currency_units(cls, value: Decimal) -> Decimal:
        if value != value.to_integral_value():
            raise ValueError("Project cost must use whole currency units for MES+ADD1U")
        return value

class ProjectRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: str
    process_id: str
    title: str
    description: str
    cost: Decimal
    category: ProjectCategory
    size_class: ProjectSizeClass

class BallotCreate(BaseModel):
    # Test-only pseudonymous identifier; not identity verification.
    voter_key: str = Field(min_length=8, max_length=128)

    @field_validator("voter_key")
    @classmethod
    def normalize_voter_key(cls, value: str) -> str:
        # Canonicalize surrounding whitespace before reserved-prefix and
        # uniqueness checks; this is not identity verification.
        value = value.strip()
        if not value:
            raise ValueError("Voter key must contain non-whitespace characters")
        return value

    approved_project_ids: list[str] = Field(min_length=1, max_length=500)


class ProjectBulkCreate(BaseModel):
    projects: list[ProjectCreate] = Field(min_length=1, max_length=100)
