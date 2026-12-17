from datetime import datetime
from decimal import Decimal
from typing import Optional

from pydantic import (
    BaseModel,
    Field,
    ConfigDict,
    HttpUrl,
    StrictInt,
    StrictBool,
    field_validator,
    model_validator,
)
import re
from pydantic import EmailStr


def clean_required_text(
    value: str,
    minimum_length: int = 2
) -> str:
    value = value.strip()

    if len(value) < minimum_length:
        raise ValueError(
            f"Must contain at least {minimum_length} characters."
        )

    return value

def clean_optional_text(value: str | None) -> str | None:
    if value is None:
        return None

    value = value.strip()

    return value if value else None


class ProductCreate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    name: str = Field(min_length=2, max_length=100)
    description: str | None = Field(default=None, max_length=500)
    category: str = Field(min_length=2, max_length=50)

    price: Decimal = Field(
        gt=0,
        le=Decimal("9999999.99"),
        max_digits=9,
        decimal_places=2
    )

    stock_quantity: StrictInt = Field(ge=0, le=999999)

    @field_validator("name", "category")
    @classmethod
    def validate_required_text(cls, value):
        return clean_required_text(value)

    @field_validator("description")
    @classmethod
    def validate_description(cls, value):
        return clean_optional_text(value)


class ProductReplace(BaseModel):
    """Require all editable product fields for PUT."""

    model_config = ConfigDict(extra="forbid")

    name: str = Field(min_length=2, max_length=100)
    category: str = Field(min_length=2, max_length=50)
    description: str | None = Field(default=None, max_length=500)

    price: Decimal = Field(
        gt=0,
        le=Decimal("9999999.99"),
        max_digits=9,
        decimal_places=2
    )

    is_active: StrictBool
    image_url: HttpUrl | None = None

    @field_validator("name", "category")
    @classmethod
    def validate_required_text(cls, value):
        return clean_required_text(value)

    @field_validator("description")
    @classmethod
    def validate_description(cls, value):
        return clean_optional_text(value)


class ProductUpdate(BaseModel):
    """Allow partial product updates through PATCH."""

    model_config = ConfigDict(extra="forbid")

    name: str | None = Field(default=None, min_length=2, max_length=100)
    category: str | None = Field(default=None, min_length=2, max_length=50)
    description: str | None = Field(default=None, max_length=500)

    price: Decimal | None = Field(
        default=None,
        gt=0,
        le=Decimal("9999999.99"),
        max_digits=9,
        decimal_places=2
    )

    is_active: StrictBool | None = None
    image_url: HttpUrl | None = None

    @field_validator("name", "category")
    @classmethod
    def validate_required_text(cls, value):
        if value is None:
            return value
        return clean_required_text(value)

    @field_validator("description")
    @classmethod
    def validate_description(cls, value):
        return clean_optional_text(value)

    @model_validator(mode="after")
    def validate_update(self):
        if not self.model_fields_set:
            raise ValueError("At least one field must be provided.")

        non_nullable_fields = {
            "name",
            "category",
            "price",
            "is_active"
        }

        for field_name in non_nullable_fields:
            if (
                field_name in self.model_fields_set
                and getattr(self, field_name) is None
            ):
                raise ValueError(f"{field_name} cannot be null.")

        return self


class StockRestock(BaseModel):
    model_config = ConfigDict(extra="forbid")

    quantity: StrictInt = Field(gt=0, le=999999)
    reason: str = Field(min_length=3, max_length=255)

    @field_validator("reason")
    @classmethod
    def validate_reason(cls, value):
        return clean_required_text(value)


class StockCorrection(BaseModel):
    model_config = ConfigDict(extra="forbid")

    actual_quantity: StrictInt = Field(ge=0, le=999999)
    reason: str = Field(min_length=3, max_length=255)

    @field_validator("reason")
    @classmethod
    def validate_reason(cls, value):
        return clean_required_text(value)


class ProductResponse(BaseModel):
    id: int
    name: str
    description: str | None
    category: str
    price: Decimal
    stock_quantity: int
    created_at: datetime | None = None
    is_active: bool
    image_url: str | None = None
    model_config = ConfigDict(from_attributes=True)



# class ProductUpdate(BaseModel):
#     name: str | None = Field(default=None, min_length=2, max_length=100)
#     description: str | None = None
#     category: str | None = Field(default=None, min_length=2, max_length=100)
#     price: float | None = Field(default=None, gt=0)
#     stock_quantity: int | None = Field(default=None, ge=0)
#     is_active: bool | None = None
#     image_url: str | None = None



class StockMovementResponse(BaseModel):
    id: int
    product_id: int
    movement_type: str
    quantity_change: int
    previous_quantity: int
    new_quantity: int
    reason: str | None
    created_at: datetime
    model_config = ConfigDict(from_attributes=True)



class SaleItemCreate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    product_id: StrictInt = Field(
        gt=0,
        le=2147483647
    )

    quantity: StrictInt = Field(
        gt=0,
        le=999999
    )



class SaleCreate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    customer_id: StrictInt | None = Field(
        default=None,
        gt=0,
        le=2147483647
    )

    items: list[SaleItemCreate] = Field(
        min_length=1,
        max_length=50
    )

    @model_validator(mode="after")
    def validate_sale_items(self):
        product_ids = [
            item.product_id for item in self.items
        ]

        if len(product_ids) != len(set(product_ids)):
            raise ValueError(
                "Duplicate products are not allowed in one sale."
            )

        return self



    
class SaleItemResponse(BaseModel):
    id: int
    product_id: int
    quantity: int
    unit_price: float
    subtotal: float

    model_config = ConfigDict(from_attributes=True)


class SaleResponse(BaseModel):
    id: int
    total_amount: float
    created_at: datetime
    items: list[SaleItemResponse]
    customer_id: int | None
    
    model_config = ConfigDict(from_attributes=True)


class CustomerCreate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    full_name: str = Field(
        min_length=2,
        max_length=60
    )

    phone: str | None = Field(
        default=None,
        max_length=30
    )

    email: EmailStr | None = None

    @field_validator("full_name", mode="before")
    @classmethod
    def validate_name(cls, value):
        if isinstance(value, str):
            return clean_required_text(value)
        return value

    @field_validator("phone", mode="before")
    @classmethod
    def validate_phone(cls, value):
        return clean_optional_text(value)

    @field_validator("phone")
    @classmethod
    def check_phone_format(cls, value):
        if value is None:
            return None

        if not re.fullmatch(r"[+0-9().\-\s]+", value):
            raise ValueError("Invalid phone number characters.")

        digits = re.sub(r"\D", "", value)

        if not 7 <= len(digits) <= 15:
            raise ValueError(
                "Phone number must contain 7 to 15 digits."
            )

        return value

    @field_validator("email", mode="before")
    @classmethod
    def clean_email(cls, value):
        return clean_optional_text(value)


class CustomerUpdate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    full_name: str | None = Field(
        default=None,
        min_length=2,
        max_length=60
    )

    phone: str | None = Field(
        default=None,
        max_length=30
    )

    email: EmailStr | None = None

    @field_validator("full_name", mode="before")
    @classmethod
    def validate_name(cls, value):
        if value is None:
            return None
        if isinstance(value, str):
            return clean_required_text(value)
        return value

    @field_validator("phone", mode="before")
    @classmethod
    def clean_phone(cls, value):
        return clean_optional_text(value)

    @field_validator("phone")
    @classmethod
    def check_phone_format(cls, value):
        if value is None:
            return None

        if not re.fullmatch(r"[+0-9().\-\s]+", value):
            raise ValueError("Invalid phone number characters.")

        digits = re.sub(r"\D", "", value)

        if not 7 <= len(digits) <= 15:
            raise ValueError(
                "Phone number must contain 7 to 15 digits."
            )

        return value

    @field_validator("email", mode="before")
    @classmethod
    def clean_email(cls, value):
        return clean_optional_text(value)

    @model_validator(mode="after")
    def validate_update(self):
        if not self.model_fields_set:
            raise ValueError("At least one field must be provided.")

        if (
            "full_name" in self.model_fields_set
            and self.full_name is None
        ):
            raise ValueError("Customer name cannot be null.")

        return self


class CustomerStatusUpdate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    is_active: StrictBool


class CustomerResponse(BaseModel):
    id: int
    full_name: str
    phone: Optional[str]
    email: Optional[str]
    is_active: bool
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)



# class UserResponse(BaseModel):
#     id: int
#     username: str
#     role: str
#     is_active: bool

#     model_config = ConfigDict(from_attributes=True)


class TokenResponse(BaseModel):
    access_token: str
    token_type: str


class LoginTokenResponse(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str




class RefreshTokenRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    refresh_token: str = Field(
        min_length=1,
        max_length=4096
    )


class StaffCreate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    username: str = Field(
        min_length=3,
        max_length=100
    )

    password: str = Field(
        min_length=8,
        max_length=128
    )

    @field_validator("username", mode="before")
    @classmethod
    def clean_username(cls, value):
        if isinstance(value, str):
            return clean_required_text(value, minimum_length=3)
        return value


class StaffUserResponse(BaseModel):
    id: int
    user_name: str = Field( validation_alias="username",serialization_alias="user_name")
    role: str
    is_active: bool
    created_at: datetime | None = None

    model_config = ConfigDict(from_attributes=True)


class ProductBulkCreate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    products: list[ProductCreate] = Field(
        min_length=1,
        max_length=100
    )