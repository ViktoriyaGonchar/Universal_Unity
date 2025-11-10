"""
E-commerce Pydantic schemas
"""
from pydantic import BaseModel, Field, EmailStr
from typing import Optional, Dict, Any, List


class CreateShopRequest(BaseModel):
    """Create shop request schema"""
    shop_name: str = Field(..., description="Shop name")
    template: str = Field("modern", description="Template name: modern, classic, minimal")
    products: Optional[List[Dict[str, Any]]] = Field(None, description="Optional initial products")
    payment_methods: Optional[List[str]] = Field(None, description="Payment methods")


class Product(BaseModel):
    """Product schema"""
    name: str
    description: Optional[str] = None
    price: float
    category: Optional[str] = None
    image_url: Optional[str] = None
    stock: Optional[int] = None


class AddProductRequest(BaseModel):
    """Add product request schema"""
    shop_id: str = Field(..., description="Shop ID")
    product: Product = Field(..., description="Product information")


class AddToCartRequest(BaseModel):
    """Add to cart request schema"""
    shop_id: str = Field(..., description="Shop ID")
    product_id: str = Field(..., description="Product ID")
    quantity: int = Field(1, description="Quantity")


class CreateOrderRequest(BaseModel):
    """Create order request schema"""
    shop_id: str = Field(..., description="Shop ID")
    customer_info: Dict[str, Any] = Field(..., description="Customer information")
    payment_method: str = Field(..., description="Payment method")


class ShopInfo(BaseModel):
    """Shop information schema"""
    shop_id: str
    shop_name: str
    template: str
    product_count: int
    order_count: int
    created_at: str


class ProcessPaymentRequest(BaseModel):
    """Process payment request schema"""
    amount: float = Field(..., description="Payment amount")
    currency: str = Field("USD", description="Currency code")
    payment_method: str = Field(..., description="Payment method: card, paypal, crypto, bank_transfer")
    payment_data: Dict[str, Any] = Field(..., description="Payment method specific data")
    order_id: Optional[str] = Field(None, description="Optional order ID")


class PaymentResponse(BaseModel):
    """Payment response schema"""
    success: bool
    message: Optional[str] = None
    payment_id: Optional[str] = None
    transaction_id: Optional[str] = None
    payment: Optional[Dict[str, Any]] = None
    error: Optional[str] = None

