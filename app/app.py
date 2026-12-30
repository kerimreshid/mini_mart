

from fastapi import (
    Body,
    FastAPI,
    Depends,
    HTTPException,
    status,
    Query,
    Path,
    Body,
    Form
)

from contextlib import asynccontextmanager
from sqlalchemy.orm import Session
from app import schema
from app.schema import ProductCreate, ProductReplace, ProductResponse, ProductUpdate, StockRestock, StockCorrection, StockMovementResponse, SaleItemCreate, SaleResponse, SaleCreate, SaleItemResponse, CustomerResponse, CustomerUpdate, CustomerCreate, CustomerStatusUpdate, StaffUserResponse, StaffCreate, ProductBulkCreate
from app.security import hash_password

from decimal import Decimal
from app import models  
from typing import Literal
from fastapi import UploadFile, File
from app.imagekit_client import imagekit

from app.database import Base, engine, get_db
from app import models

from fastapi.security import OAuth2PasswordBearer

from jwt.exceptions import InvalidTokenError
from app.security import (
    verify_password,
    create_access_token,
    create_refresh_token,
    decode_access_token,
    decode_refresh_token
)

MAX_DATABASE_ID = 2147483647
MAX_SEARCH_LENGTH = 100
MAX_PAGE_SIZE = 100
MAX_SKIP = 1000000



oauth2_scheme = OAuth2PasswordBearer(
    tokenUrl="/auth/login"
)





def get_current_user(
    token: str = Depends(oauth2_scheme),
    db: Session = Depends(get_db)
):
    credentials_exception = HTTPException(
        status_code=401,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"}
    )

    try:
        payload = decode_access_token(token)

        username = payload.get("sub")

        if not isinstance(username, str) or not username:
            raise credentials_exception

    except InvalidTokenError:
        raise credentials_exception

    user = db.query(models.User).filter(
        models.User.username == username
    ).first()

    if user is None or not user.is_active:
        raise credentials_exception

    return user


# def require_staff(
#     current_user: models.User = Depends(get_current_user)
# ):
#     return current_user

def require_staff(
    current_user: models.User = Depends(get_current_user)
):
    if current_user.role not in ["admin", "cashier"]:
        raise HTTPException(
            status_code=403,
            detail="Staff access required"
        )

    return current_user



def require_admin(
    current_user: models.User = Depends(require_staff)
):
    if current_user.role != "admin":
        raise HTTPException(
            status_code=403,
            detail="Admin access required"
        )

    return current_user


# def require_staff(
#     current_user: models.User = Depends(get_current_user)
# ):
#     return current_user



@asynccontextmanager
async def lifespan(app: FastAPI):
    Base.metadata.create_all(bind=engine)
    yield

app = FastAPI(lifespan=lifespan)



@app.post(
    "/staff",
    response_model=schema.StaffUserResponse,
    status_code=201
)
def create_staff(
    staff_data: schema.StaffCreate,
    db: Session = Depends(get_db),
    current_admin: models.User = Depends(require_admin)
):
    # 1. Check whether the username already exists
    existing_user = db.query(models.User).filter(
        models.User.username == staff_data.username
    ).first()

    if existing_user:
        raise HTTPException(
            status_code=409,
            detail="Username already exists"
        )

    # 2. Create the new cashier account
    new_staff = models.User(
        username=staff_data.username,
        hashed_password=hash_password(staff_data.password),
        role="cashier",
        is_active=True
    )

    # 3. Save the account to PostgreSQL
    db.add(new_staff)
    db.commit()
    db.refresh(new_staff)

    # 4. Return the safe user information
    return new_staff


@app.get("/auth/staff-check")
def staff_check(
    current_user: models.User = Depends(require_staff)
):
    return {
        "message": "Staff access granted",
        "username": current_user.username,
        "role": current_user.role
    }



@app.get("/auth/admin-check")
def admin_check(
    current_user: models.User = Depends(require_admin)
):
    return {
        "message": "Admin access granted",
        "username": current_user.username,
        "role": current_user.role
    }





@app.get("/")
def home():
    return {"message": "Welcome to MiniMart API!"}

@app.post(
    "/auth/login",
    response_model=schema.LoginTokenResponse
)
def login(
    username: str = Form(
        ...,
        min_length=3,
        max_length=100
    ),
    password: str = Form(
        ...,
        min_length=8,
        max_length=128
    ),
    db: Session = Depends(get_db)
):
    username = username.strip()

    user = db.query(models.User).filter(
        models.User.username == username
    ).first()

    if user is None or not verify_password(
        password,
        user.hashed_password
    ):
        raise HTTPException(
            status_code=401,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate": "Bearer"}
        )

    if not user.is_active:
        raise HTTPException(
            status_code=403,
            detail="This account is inactive"
        )

    access_token = create_access_token(
        data={"sub": user.username}
    )

    refresh_token = create_refresh_token(
        data={"sub": user.username}
    )

    return {
        "access_token": access_token,
        "refresh_token": refresh_token,
        "token_type": "bearer"
    }


@app.post(
    "/auth/refresh",
    response_model=schema.TokenResponse
)
def refresh_access_token(
    token_data: schema.RefreshTokenRequest,
    db: Session = Depends(get_db)
):
    try:
        payload = decode_refresh_token(
            token_data.refresh_token
        )

        username = payload.get("sub")

        if not isinstance(username, str) or not username:
            raise InvalidTokenError("Invalid token subject")

    except InvalidTokenError:
        raise HTTPException(
            status_code=401,
            detail="Invalid or expired refresh token",
            headers={"WWW-Authenticate": "Bearer"}
        )

    user = db.query(models.User).filter(
        models.User.username == username
    ).first()

    if user is None or not user.is_active:
        raise HTTPException(
            status_code=401,
            detail="Invalid or expired refresh token"
        )

    new_access_token = create_access_token(
        data={"sub": user.username}
    )

    return {
        "access_token": new_access_token,
        "token_type": "bearer"
    }




@app.get(
    "/auth/me",
    response_model=StaffUserResponse
)
def get_my_account(
    current_user: models.User = Depends(get_current_user)
):
    return current_user





# CREATE PRODUCT

@app.post(
    "/products",
    response_model=ProductResponse,
    status_code=status.HTTP_201_CREATED
)
def create_product(
    product: ProductCreate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(require_admin)
):
    try:
        new_product = models.Product(**product.model_dump())

        db.add(new_product)
        db.flush()

        if new_product.stock_quantity > 0:
            opening_movement = models.InventoryMovement(
                product_id=new_product.id,
                movement_type="opening",
                quantity_change=new_product.stock_quantity,
                previous_quantity=0,
                new_quantity=new_product.stock_quantity,
                reason="Initial product stock"
            )

            db.add(opening_movement)

        db.commit()
        db.refresh(new_product)

        return new_product

    except Exception:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail="Could not create product"
        )



@app.post(
    "/products/bulk",
    response_model=list[schema.ProductResponse],
    status_code=201
)
def create_products_bulk(
    products: list[schema.ProductCreate] = Body(
        min_length=1,
        max_length=100
    ),
    db: Session = Depends(get_db),
    current_user: models.User = Depends(require_admin)
):
    try:
        if not products:
            raise HTTPException(
                status_code=400,
                detail="Product list cannot be empty"
            )

        new_products = [
            models.Product(**product.model_dump())
            for product in products
        ]

        db.add_all(new_products)
        db.flush()

        opening_movements = [
            models.InventoryMovement(
                product_id=product.id,
                movement_type="opening",
                quantity_change=product.stock_quantity,
                previous_quantity=0,
                new_quantity=product.stock_quantity,
                reason="Initial product stock"
            )
            for product in new_products
            if product.stock_quantity > 0
        ]

        if opening_movements:
            db.add_all(opening_movements)

        db.commit()

        for product in new_products:
            db.refresh(product)

        return new_products

    except HTTPException:
        db.rollback()
        raise

    except Exception:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail="Could not create products"
        )




@app.post("/products/{product_id}/image")
def upload_product_image(
    product_id: int,
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    current_user: models.User = Depends(require_admin)
):
    # Find the product
    product = db.query(models.Product).filter(
        models.Product.id == product_id
    ).first()

    if product is None:
        raise HTTPException(
            status_code=404,
            detail="Product not found"
        )

    # Validate image type
    allowed_types = [
        "image/jpeg",
        "image/png",
        "image/webp"
    ]

    if file.content_type not in allowed_types:
        raise HTTPException(
            status_code=400,
            detail="Only JPEG, PNG, and WEBP images are allowed"
        )

    # Read image data (maximum 5 MB)
    image_data = file.file.read(5 * 1024 * 1024 + 1)

    if not image_data:
        raise HTTPException(
            status_code=400,
            detail="Uploaded file is empty"
        )

    if len(image_data) > 5 * 1024 * 1024:
        raise HTTPException(
            status_code=400,
            detail="Image size must not exceed 5 MB"
        )

    # Upload image to ImageKit
    try:
        upload_result = imagekit.files.upload(
            file=image_data,
            file_name=f"product-{product_id}-{file.filename}",
            folder="/products"
        )

    except Exception as exc:
        raise HTTPException(
            status_code=502,
            detail="Image upload failed"
        ) from exc

    # Save ImageKit URL in PostgreSQL
    product.image_url = upload_result.url

    db.commit()
    db.refresh(product)

    return {
        "message": "Product image uploaded successfully",
        "image_url": product.image_url
    }





@app.get("/products", response_model=list[ProductResponse])
def get_products(
    search: str | None = Query(default=None, max_length=MAX_SEARCH_LENGTH),
    category: str | None = Query(default=None, min_length=1, max_length=50),
    min_price: Decimal | None = Query(default=None, ge=0, le=Decimal("9999999.99")),
    max_price: Decimal | None = Query(default=None, ge=0, le=Decimal("9999999.99")),
    
    is_active: bool = Query(default=True),

    sort_by: Literal["id", "name", "price", "created_at"] = Query(default="id"),
    sort_order: Literal["asc", "desc"] = Query(default="asc"),

    skip: int = Query(default=0, ge=0, le=MAX_SKIP),
    limit: int = Query(default=20, ge=1, le=MAX_PAGE_SIZE),

    db: Session = Depends(get_db),
    current_user: models.User = Depends(require_staff)
):
    query = db.query(models.Product)

    # Validate price range
    if (
        min_price is not None
        and max_price is not None
        and min_price > max_price
    ):
        raise HTTPException(
            status_code=422,
            detail="Minimum price cannot be greater than maximum price"
        )

    # Filter by active status
    query = query.filter(
        models.Product.is_active == is_active
    )

    # Search by product name
    if search:
        query = query.filter(
            models.Product.name.ilike(f"%{search}%")
        )

    # Filter by category
    if category:
        query = query.filter(
            models.Product.category.ilike(category)
        )

    # Filter by minimum price
    if min_price is not None:
        query = query.filter(
            models.Product.price >= min_price
        )

    # Filter by maximum price
    if max_price is not None:
        query = query.filter(
            models.Product.price <= max_price
        )

    # Sorting
    sort_column = getattr(models.Product, sort_by)

    if sort_order == "asc":
        query = query.order_by(sort_column.asc())
    else:
        query = query.order_by(sort_column.desc())

    # Pagination
    products = query.offset(skip).limit(limit).all()

    return products



# GET ONE PRODUCT

@app.get("/products/{product_id}", response_model=ProductResponse)
def get_product(product_id: int = Path(gt=0, le=MAX_DATABASE_ID), db: Session = Depends(get_db), current_user: models.User = Depends(require_staff)):
    product = db.query(models.Product).filter(
        models.Product.id == product_id,
        models.Product.is_active == True
    ).first()

    if product is None:
        raise HTTPException(
            status_code=404,
            detail="Product not found"
        )

    return product




@app.get(
    "/products/{product_id}/Movements",
    response_model=list[StockMovementResponse]
)
def get_product_movements(
    product_id: int = Path(gt=0, le=MAX_DATABASE_ID),
    db: Session = Depends(get_db),
    current_user: models.User = Depends(require_staff)
):
    product = db.query(models.Product).filter(
        models.Product.id == product_id
    ).first()

    if product is None:
        raise HTTPException(
            status_code=404,
            detail="Product not found"
        )

    movements = db.query(
        models.InventoryMovement
    ).filter(
        models.InventoryMovement.product_id == product_id
    ).order_by(
        models.InventoryMovement.created_at.desc(),
        models.InventoryMovement.id.desc()
    ).all()

    return movements




@app.get(
    "/inventory/low-stock",
    response_model=list[ProductResponse]
)
def get_low_stock_products(
    threshold: int = Query(default=10, ge=0, le=999999),
    db: Session = Depends(get_db),
    current_user: models.User = Depends(require_staff)
):
    products = db.query(models.Product).filter(
        models.Product.is_active.is_(True),
        models.Product.stock_quantity <= threshold
    ).order_by(
        models.Product.stock_quantity.asc()
    ).all()

    return products




@app.put("/products/{product_id}", response_model=ProductResponse)
def update_product(
    updated_product: ProductReplace,
    product_id: int = Path(gt=0, le=MAX_DATABASE_ID),
    db: Session = Depends(get_db),
    current_user: models.User = Depends(require_admin)
):
    try:
        product = db.query(models.Product).filter(
            models.Product.id == product_id
        ).first()

        if product is None:
            raise HTTPException(
                status_code=404,
                detail="Product not found"
            )

        update_data = updated_product.model_dump()

        for key, value in update_data.items():
            setattr(product, key, value)

        db.commit()
        db.refresh(product)

        return product

    except HTTPException:
        db.rollback()
        raise

    except Exception:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail="Could not update product"
        )




@app.patch("/products/{product_id}", response_model=ProductResponse)
def patch_product(
    product_id: int = Path(gt=0, le=MAX_DATABASE_ID),
    updated_data: ProductUpdate = ...,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(require_admin)
):
    try:
        product = db.query(models.Product).filter(
            models.Product.id == product_id
        ).first()

        if product is None:
            raise HTTPException(
                status_code=404,
                detail="Product not found"
            )

        update_data = updated_data.model_dump(exclude_unset=True)

        for key, value in update_data.items():
            setattr(product, key, value)

        db.commit()
        db.refresh(product)

        return product

    except HTTPException:
        db.rollback()
        raise

    except Exception:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail="Could not update product"
        )



@app.patch(
    "/products/{product_id}/stock",
    response_model=ProductResponse
)
def correct_product_stock(
    stock_data: StockCorrection,

    product_id: int= Path(gt=0, le=MAX_DATABASE_ID),
    db: Session = Depends(get_db),
    current_user: models.User = Depends(require_admin)
):
    product = db.query(models.Product).filter(
        models.Product.id == product_id
    ).with_for_update().first()

    if product is None:
        raise HTTPException(
            status_code=404,
            detail="Product not found"
        )

    previous_quantity = product.stock_quantity

    new_quantity = stock_data.actual_quantity

    if previous_quantity == new_quantity:
        raise HTTPException(
            status_code=400,
            detail="Stock quantity is already correct"
        )

    quantity_change = new_quantity - previous_quantity

    try:
        product.stock_quantity = new_quantity

        movement = models.InventoryMovement(
            product_id=product.id,
            movement_type="correction",
            quantity_change=quantity_change,
            previous_quantity=previous_quantity,
            new_quantity=new_quantity,
            reason=stock_data.reason
        )

        db.add(movement)
        db.commit()
        db.refresh(product)

    except Exception:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail="Could not complete stock correction"
        )

    return product



@app.post(
    "/products/{product_id}/restock",
    response_model=ProductResponse
)
def restock_product(
    stock_data: StockRestock,

    product_id: int= Path(gt=0, le=MAX_DATABASE_ID),
    db: Session = Depends(get_db),
    current_user: models.User = Depends(require_admin)
):
    product = db.query(models.Product).filter(
        models.Product.id == product_id
    ).with_for_update().first()

    if product is None:
        raise HTTPException(
            status_code=404,
            detail="Product not found"
        )

    previous_quantity = product.stock_quantity

    new_quantity = previous_quantity + stock_data.quantity

    try:
        product.stock_quantity = new_quantity

        movement = models.InventoryMovement(
            product_id=product.id,
            movement_type="restock",
            quantity_change=stock_data.quantity,
            previous_quantity=previous_quantity,
            new_quantity=new_quantity,
            reason="Supplier delivery"
        )

        db.add(movement)
        db.commit()
        db.refresh(product)

    except Exception:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail="Could not complete stock restocking"
        )

    return product




@app.delete("/products/{product_id}")
def delete_product(
    product_id: int= Path(gt=0, le=MAX_DATABASE_ID),
    db: Session = Depends(get_db),
    current_user: models.User = Depends(require_admin)
):
    product = db.query(models.Product).filter(
        models.Product.id == product_id
    ).first()

    if product is None:
        raise HTTPException(
            status_code=404,
            detail="Product not found"
        )

    db.delete(product)
    db.commit()

    return {
        "message": "Product deleted successfully"
    }




@app.post(
    "/sales",
    response_model=SaleResponse,
    status_code=status.HTTP_201_CREATED
)
def create_sale(
    sale_data: SaleCreate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(require_staff)
):
    try:
        # Step 0: Validate customer (if provided).
        customer = None

        if sale_data.customer_id is not None:
            customer = db.query(models.Customer).filter(
                models.Customer.id == sale_data.customer_id
            ).first()

            if not customer:
                raise HTTPException(
                    status_code=404,
                    detail="Customer not found"
                )

            if not customer.is_active:
                raise HTTPException(
                    status_code=409,
                    detail="Customer is inactive"
                )

        # Step 1: Reject repeated product IDs.
        product_ids = [
            item.product_id for item in sale_data.items
        ]

        if len(product_ids) != len(set(product_ids)):
            raise HTTPException(
                status_code=422,
                detail="A product can only appear once in a sale"
            )

        # Step 2: Find and lock all requested products.
        # Lock in sorted order to reduce deadlock risk.
        products = {}

        for product_id in sorted(product_ids):
            product = db.query(models.Product).filter(
                models.Product.id == product_id
            ).with_for_update().first()

            if product is None:
                raise HTTPException(
                    status_code=404,
                    detail=f"Product {product_id} not found"
                )

            if not product.is_active:
                raise HTTPException(
                    status_code=409,
                    detail=f"Product {product_id} is inactive"
                )

            products[product_id] = product

        # Step 3: Check available stock before changing anything.
        for item in sale_data.items:
            product = products[item.product_id]

            if product.stock_quantity < item.quantity:
                raise HTTPException(
                    status_code=409,
                    detail=(
                        f"Insufficient stock for {product.name}. "
                        f"Available product amount: {product.stock_quantity}, "
                        f"You requested: {item.quantity}"
                    )
                )

        # Step 4: Create the sale and connect the customer.
        sale = models.Sale(
            customer_id=customer.id if customer else None,
            total_amount=Decimal("0.00")
        )

        db.add(sale)
        db.flush()

        total_amount = Decimal("0.00")

        # Step 5: Process each product.
        for item in sale_data.items:
            product = products[item.product_id]

            previous_quantity = product.stock_quantity
            new_quantity = previous_quantity - item.quantity

            unit_price = Decimal(str(product.price))
            subtotal = unit_price * item.quantity

            total_amount += subtotal

            # Reduce product stock.
            product.stock_quantity = new_quantity

            # Create sale item.
            sale_item = models.SaleItem(
                sale_id=sale.id,
                product_id=product.id,
                quantity=item.quantity,
                unit_price=unit_price,
                subtotal=subtotal
            )

            db.add(sale_item)

            # Record inventory movement.
            movement = models.InventoryMovement(
                product_id=product.id,
                movement_type="sale",
                quantity_change=-item.quantity,
                previous_quantity=previous_quantity,
                new_quantity=new_quantity,
                reason=f"Sale #{sale.id}"
            )

            db.add(movement)

        # Step 6: Save the final total.
        sale.total_amount = total_amount

        # Step 7: Commit all changes together.
        db.commit()

        db.refresh(sale)

        return sale

    except HTTPException:
        db.rollback()
        raise

    except Exception:
        db.rollback()

        raise HTTPException(
            status_code=500,
            detail="Could not complete the sale"
        )




@app.get(
    "/sales",
    response_model=list[SaleResponse]
)
def get_sales(
    skip: int = Query(default=0, ge=0, le=MAX_SKIP),
    limit: int = Query(default=10, ge=1,  le=MAX_PAGE_SIZE),
    db: Session = Depends(get_db),
    current_user: models.User = Depends(require_staff)
):

    sales = db.query(models.Sale).order_by(
        models.Sale.created_at.desc(),
        models.Sale.id.desc()
    ).offset(skip).limit(limit).all()

    return sales




@app.get(
    "/sales/{sale_id}",
    response_model=SaleResponse
)
def get_sale(
    sale_id: int= Path(gt=0, le=MAX_DATABASE_ID),
    db: Session = Depends(get_db),
    current_user: models.User = Depends(require_staff)
):
    sale = db.query(models.Sale).filter(
        models.Sale.id == sale_id
    ).first()

    if sale is None:
        raise HTTPException(
            status_code=404,
            detail="Sale not found"
        )

    return sale






@app.post("/customers", response_model=CustomerResponse, status_code=201)
def create_customer(
    customer_data: CustomerCreate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(require_staff)
):
    customer = models.Customer(**customer_data.model_dump())

    db.add(customer)
    db.commit()
    db.refresh(customer)

    return customer



@app.post(
    "/customers/bulk",
    response_model=list[CustomerResponse],
    status_code=201
)
def create_customers_bulk(
    customers_data: list[CustomerCreate],
    db: Session = Depends(get_db),
    current_user: models.User = Depends(require_admin)
):
    # Step 1: Check the number of customers
    if not customers_data or len(customers_data) > 50:
        raise HTTPException(
            status_code=400,
            detail="Provide between 1 and 50 customers"
        )

    # Step 2: Convert Pydantic schemas into SQLAlchemy objects
    customers = [
        models.Customer(**customer.model_dump())
        for customer in customers_data
    ]

    # Step 3: Insert all customers
    try:
        db.add_all(customers)
        db.commit()

        # Step 4: Refresh records to retrieve database-generated values
        for customer in customers:
            db.refresh(customer)

    except Exception:
        db.rollback()
        raise

    # Step 5: Return all created customers
    return customers


@app.get("/customers", response_model=list[CustomerResponse])
def get_customers(
    search: str | None = Query(default=None, max_length=MAX_SEARCH_LENGTH),
    skip: int = Query(default=0, ge=0, le=MAX_SKIP),
    limit: int = Query(default=20, ge=1, le=MAX_PAGE_SIZE),
    db: Session = Depends(get_db),
    current_user: models.User = Depends(require_staff)
):
    query = db.query(models.Customer).filter(models.Customer.is_active == True)

    if search:
        query = query.filter(
            models.Customer.full_name.ilike(f"%{search}%")
        )

    return query.order_by(models.Customer.id.desc()).offset(skip).limit(limit).all()



@app.get("/customers/{customer_id}", response_model=CustomerResponse)
def get_customer(
    customer_id: int= Path(gt=0, le=MAX_DATABASE_ID),
    db: Session = Depends(get_db),
    current_user: models.User = Depends(require_staff)
):
    customer = db.query(models.Customer).filter(
        models.Customer.id == customer_id
    ).first()

    if not customer:
        raise HTTPException(status_code=404, detail="Customer not found")

    return customer




@app.patch("/customers/{customer_id}", response_model=CustomerResponse)
def update_customer(
    customer_data: CustomerUpdate,
    customer_id: int= Path(gt=0, le=MAX_DATABASE_ID),
    db: Session = Depends(get_db),
    current_user: models.User = Depends(require_admin)
):
    customer = db.query(models.Customer).filter(
        models.Customer.id == customer_id
    ).first()

    if not customer:
        raise HTTPException(status_code=404, detail="Customer not found")

    updates = customer_data.model_dump(exclude_unset=True)

    for key, value in updates.items():
        setattr(customer, key, value)

    db.commit()
    db.refresh(customer)

    return customer


@app.patch("/customers/{customer_id}/status")
def update_customer_status(
    status_data: CustomerStatusUpdate,

    customer_id: int= Path(gt=0, le=MAX_DATABASE_ID),
    db: Session = Depends(get_db),
    current_user: models.User = Depends(require_admin)
):
    customer = db.query(models.Customer).filter(
        models.Customer.id == customer_id
    ).first()

    if not customer:
        raise HTTPException(
            status_code=404,
            detail="Customer not found"
        )

    customer.is_active = status_data.is_active

    db.commit()
    db.refresh(customer)

    return {
        "message": "Customer status updated successfully",
        "customer_id": customer.id,
        "is_active": customer.is_active
    }





@app.delete("/customers/{customer_id}")
def delete_customer(
    customer_id: int= Path(gt=0, le=MAX_DATABASE_ID),
    db: Session = Depends(get_db),
    current_user: models.User = Depends(require_admin)
):
    # Find customer
    customer = db.query(models.Customer).filter(
        models.Customer.id == customer_id
    ).first()

    if not customer:
        raise HTTPException(
            status_code=404,
            detail="Customer not found"
        )

    # Check whether customer has historical sales
    sale = db.query(models.Sale).filter(
        models.Sale.customer_id == customer_id
    ).first()

    if sale:
        raise HTTPException(
            status_code=409,
            detail="Cannot permanently delete a customer with sales history. Deactivate instead."
        )

    db.delete(customer)
    db.commit()

    return {
        "message": "Customer deleted successfully",
        "customer_id": customer_id
    }



@app.delete("/customers")
def delete_all_customers(
    db: Session = Depends(get_db),
    current_user: models.User = Depends(require_admin)
):
    # Check whether any customer is linked to a sale
    sale = db.query(models.Sale).filter(
        models.Sale.customer_id.isnot(None)
    ).first()

    if sale:
        raise HTTPException(
            status_code=409,
            detail="Cannot delete all customers because sales history exists. Deactivate customers instead."
        )

    # Get all customers
    customers = db.query(models.Customer).all()

    if not customers:
        return {
            "message": "No customers found",
            "deleted_count": 0
        }

    deleted_count = len(customers)

    # Delete customers
    for customer in customers:
        db.delete(customer)

    db.commit()

    return {
        "message": "All customers deleted successfully",
        "deleted_count": deleted_count
    }











# @app.post(
#     "/sales",
#     response_model=SaleResponse,
#     status_code=status.HTTP_201_CREATED
# )
# def create_sale(
#     sale_data: SaleCreate,
#     db: Session = Depends(get_db)
# ):
#     customer = None

#     if sale_data.customer_id is not None:
#         customer = db.query(models.Customer).filter(
#             models.Customer.id == sale_data.customer_id
#         ).first()

#     if not customer:
#         raise HTTPException(
#             status_code=404,
#             detail="Customer not found"
#         )

#     if not customer.is_active:
#         raise HTTPException(
#             status_code=409,
#             detail="Customer is inactive"
#         )
#     # Reject repeated product IDs in one sale
#     product_ids = [
#         item.product_id for item in sale_data.items
#     ]

#     if len(product_ids) != len(set(product_ids)):
#         raise HTTPException(
#             status_code=422,
#             detail="A product can only appear once in a sale"
#         )

#     try:
#         # Step 1: Find and lock all requested products.
#         # Lock in sorted order to reduce deadlock risk.
#         products = {}

#         for product_id in sorted(product_ids):
#             product = db.query(models.Product).filter(
#                 models.Product.id == product_id
#             ).with_for_update().first()

#             if product is None:
#                 raise HTTPException(
#                     status_code=404,
#                     detail=f"Product {product_id} not found"
#                 )

#             if not product.is_active:
#                 raise HTTPException(
#                     status_code=409,
#                     detail=f"Product {product_id} is inactive"
#                 )

#             products[product_id] = product

#         # Step 2: Check available stock before changing anything.
#         for item in sale_data.items:
#             product = products[item.product_id]

#             if product.stock_quantity < item.quantity:
#                 raise HTTPException(
#                     status_code=409,
#                     detail=(
#                         f"Insufficient stock for {product.name}. "
#                         f"Available product amount : {product.stock_quantity}, "
#                         f"You Requested : {item.quantity}"
#                     )
#                 )

#         # Step 3: Create the sale.
#         sale = models.Sale(total_amount=Decimal("0.00"))

#         db.add(sale)
#         db.flush()

#         total_amount = Decimal("0.00")

#         # Step 4: Process each product.
#         for item in sale_data.items:
#             product = products[item.product_id]

#             previous_quantity = product.stock_quantity

#             new_quantity = previous_quantity - item.quantity

#             unit_price = Decimal(str(product.price))

#             subtotal = unit_price * item.quantity

#             total_amount += subtotal

#             # Reduce product stock.
#             product.stock_quantity = new_quantity

#             # Create sale item.
#             sale_item = models.SaleItem(
#                 sale_id=sale.id,
#                 product_id=product.id,
#                 quantity=item.quantity,
#                 unit_price=unit_price,
#                 subtotal=subtotal
#             )

#             db.add(sale_item)

#             # Record inventory movement.
#             movement = models.InventoryMovement(
#                 product_id=product.id,
#                 movement_type="sale",
#                 quantity_change=-item.quantity,
#                 previous_quantity=previous_quantity,
#                 new_quantity=new_quantity,
#                 reason=f"Sale #{sale.id}"
#             )

#             db.add(movement)

#         # Step 5: Save the final total.
#         sale.total_amount = total_amount

#         # Step 6: Commit all changes together.
#         db.commit()

#         db.refresh(sale)

#         return sale

#     except HTTPException:
#         db.rollback()
#         raise

#     except Exception:
#         db.rollback()

#         raise HTTPException(
#             status_code=500,
#             detail="Could not complete the sale"
#         )
