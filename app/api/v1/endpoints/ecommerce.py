"""
E-commerce endpoints
"""
from fastapi import APIRouter, HTTPException
from typing import Optional, Dict, Any, List
from app.schemas.ecommerce import (
    CreateShopRequest,
    AddProductRequest,
    AddToCartRequest,
    CreateOrderRequest,
    ShopInfo,
    ProcessPaymentRequest,
    PaymentResponse
)
from app.services.shop_builder import ShopBuilderService
from app.services.payment_gateway import PaymentGatewayService
import logging

router = APIRouter()
logger = logging.getLogger(__name__)

# Initialize services
shop_builder_service = ShopBuilderService()
payment_gateway_service = PaymentGatewayService()


# Shop Builder
@router.post("/shop-builder/create")
async def shop_builder_create(request: CreateShopRequest):
    """
    Shop Builder - Create an e-commerce shop
    
    Create shops with:
    - Ready-to-use templates
    - Product management
    - Shopping cart
    - Order management
    - Payment integration
    """
    try:
        result = shop_builder_service.create_shop(
            shop_name=request.shop_name,
            template=request.template,
            products=request.products,
            payment_methods=request.payment_methods
        )
        
        if result.get("success"):
            return result
        else:
            raise HTTPException(
                status_code=400,
                detail=result.get("error", "Failed to create shop")
            )
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Shop creation error: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"Failed to create shop: {str(e)}"
        )


@router.get("/shop-builder/shops", response_model=List[ShopInfo])
async def shop_builder_list():
    """List all shops"""
    try:
        shops = shop_builder_service.list_shops()
        return [ShopInfo(**shop) for shop in shops]
    except Exception as e:
        logger.error(f"Error listing shops: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"Failed to list shops: {str(e)}"
        )


@router.get("/shop-builder/shops/{shop_id}")
async def shop_builder_get_shop(shop_id: str):
    """Get shop configuration"""
    try:
        shop = shop_builder_service.get_shop(shop_id)
        if shop:
            return {
                "status": "success",
                "shop": shop
            }
        else:
            raise HTTPException(
                status_code=404,
                detail=f"Shop '{shop_id}' not found"
            )
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting shop: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"Failed to get shop: {str(e)}"
        )


@router.post("/shop-builder/products/add")
async def shop_builder_add_product(request: AddProductRequest):
    """Add product to shop"""
    try:
        result = shop_builder_service.add_product(
            shop_id=request.shop_id,
            product=request.product.model_dump()
        )
        
        if result.get("success"):
            return result
        else:
            raise HTTPException(
                status_code=400,
                detail=result.get("error", "Failed to add product")
            )
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Product addition error: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"Failed to add product: {str(e)}"
        )


@router.post("/shop-builder/cart/add")
async def shop_builder_add_to_cart(request: AddToCartRequest):
    """Add product to cart"""
    try:
        result = shop_builder_service.add_to_cart(
            shop_id=request.shop_id,
            product_id=request.product_id,
            quantity=request.quantity
        )
        
        if result.get("success"):
            return result
        else:
            raise HTTPException(
                status_code=400,
                detail=result.get("error", "Failed to add to cart")
            )
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Cart addition error: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"Failed to add to cart: {str(e)}"
        )


@router.post("/shop-builder/orders/create")
async def shop_builder_create_order(request: CreateOrderRequest):
    """Create an order"""
    try:
        result = shop_builder_service.create_order(
            shop_id=request.shop_id,
            customer_info=request.customer_info,
            payment_method=request.payment_method
        )
        
        if result.get("success"):
            return result
        else:
            raise HTTPException(
                status_code=400,
                detail=result.get("error", "Failed to create order")
            )
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Order creation error: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"Failed to create order: {str(e)}"
        )


@router.get("/shop-builder/templates")
async def shop_builder_templates():
    """Get available shop templates"""
    try:
        templates = shop_builder_service.get_templates()
        return {
            "status": "success",
            "templates": templates,
            "count": len(templates)
        }
    except Exception as e:
        logger.error(f"Error getting templates: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"Failed to get templates: {str(e)}"
        )


# Payment Gateway
@router.post("/payment-gateway/process", response_model=PaymentResponse)
async def payment_gateway_process(request: ProcessPaymentRequest):
    """
    Payment Gateway - Process a payment
    
    Process payments with:
    - Credit/Debit cards
    - PayPal
    - Cryptocurrencies
    - Bank transfers
    """
    try:
        result = payment_gateway_service.process_payment(
            amount=request.amount,
            currency=request.currency,
            payment_method=request.payment_method,
            payment_data=request.payment_data,
            order_id=request.order_id
        )
        
        if result.get("success"):
            return PaymentResponse(**result)
        else:
            raise HTTPException(
                status_code=400,
                detail=result.get("error", "Payment processing failed")
            )
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Payment processing error: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"Payment processing failed: {str(e)}"
        )


@router.get("/payment-gateway/methods")
async def payment_gateway_methods():
    """Get supported payment methods"""
    try:
        methods = payment_gateway_service.get_supported_methods()
        return {
            "status": "success",
            "methods": methods,
            "count": len(methods)
        }
    except Exception as e:
        logger.error(f"Error getting payment methods: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"Failed to get payment methods: {str(e)}"
        )


@router.get("/payment-gateway/crypto")
async def payment_gateway_crypto():
    """Get supported cryptocurrencies"""
    try:
        crypto = payment_gateway_service.get_crypto_currencies()
        return {
            "status": "success",
            "cryptocurrencies": crypto,
            "count": len(crypto)
        }
    except Exception as e:
        logger.error(f"Error getting cryptocurrencies: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"Failed to get cryptocurrencies: {str(e)}"
        )


@router.get("/payment-gateway/payments")
async def payment_gateway_list_payments(
    order_id: Optional[str] = None,
    payment_method: Optional[str] = None
):
    """List payments with optional filters"""
    try:
        payments = payment_gateway_service.list_payments(
            order_id=order_id,
            payment_method=payment_method
        )
        return {
            "status": "success",
            "payments": payments,
            "count": len(payments)
        }
    except Exception as e:
        logger.error(f"Error listing payments: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"Failed to list payments: {str(e)}"
        )


@router.get("/payment-gateway/payments/{payment_id}")
async def payment_gateway_get_payment(payment_id: str):
    """Get payment information"""
    try:
        payment = payment_gateway_service.get_payment(payment_id)
        if payment:
            return {
                "status": "success",
                "payment": payment
            }
        else:
            raise HTTPException(
                status_code=404,
                detail=f"Payment '{payment_id}' not found"
            )
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting payment: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"Failed to get payment: {str(e)}"
        )
