from pydantic import BaseModel, ConfigDict, EmailStr, Field, model_validator


class CustomerCreate(BaseModel):
    model_config = ConfigDict(str_strip_whitespace = True)

    company_name: str = Field(min_length = 2, max_length = 150)
    contact_person: str = Field(min_length = 2, max_length = 100)
    email: EmailStr
    phone: str | None = Field(default = None, max_length = 20)



class CustomerResponse(BaseModel):
    model_config = ConfigDict(from_attributes = True)

    id: int
    company_name: str
    contact_person: str
    email: EmailStr
    phone: str | None
    is_archived: bool


class CustomerUpdate(BaseModel):
    model_config = ConfigDict(str_strip_whitespace = True, extra = "forbid")

    company_name: str | None = Field(
        default = None, min_length = 2, max_length = 150
    )

    contact_person: str | None = Field(
        default = None, min_length = 2, max_length = 100
    )

    email: EmailStr | None = None

    phone: str | None = Field(
        default = None, max_length = 20
    )

    @model_validator(mode = "after")
    def validate_required_fields(self):
        for field in ("company_name", "contact_person", "email"):
            if field in self.model_fields_set:
                if getattr(self, field) is None:
                    raise ValueError(f"{field} cannot be null!")

        return self