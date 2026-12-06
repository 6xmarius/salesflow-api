from pydantic import BaseModel, ConfigDict, EmailStr, Field


class CustomerCreate(BaseModel):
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

