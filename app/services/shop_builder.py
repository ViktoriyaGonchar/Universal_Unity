"""
Shop Builder service - E-commerce shop constructor with templates, cart and payment systems
"""
import json
from datetime import datetime
from pathlib import Path
from typing import Optional, Dict, Any, List
from app.core.config import settings


class ShopBuilderService:
    """Service for building e-commerce shops"""
    
    def __init__(self):
        self.shops_dir = Path(settings.UPLOAD_DIR) / "shop_builder"
        self.shops_dir.mkdir(parents=True, exist_ok=True)
        self.shops_file = self.shops_dir / "shops.json"
        self._shops = self._load_shops()
        self._templates = self._load_templates()
    
    def _load_shops(self) -> Dict[str, Any]:
        """Load shop definitions from file"""
        if self.shops_file.exists():
            try:
                with open(self.shops_file, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except Exception:
                return {}
        return {}
    
    def _save_shops(self):
        """Save shop definitions to file"""
        try:
            with open(self.shops_file, 'w', encoding='utf-8') as f:
                json.dump(self._shops, f, indent=2, ensure_ascii=False)
        except Exception as e:
            print(f"Error saving shops: {e}")
    
    def _load_templates(self) -> Dict[str, Any]:
        """Load shop templates"""
        return {
            "modern": {
                "name": "Modern Shop",
                "description": "Clean and modern design",
                "colors": {"primary": "#007bff", "secondary": "#6c757d"},
                "layout": "grid"
            },
            "classic": {
                "name": "Classic Shop",
                "description": "Traditional e-commerce layout",
                "colors": {"primary": "#000000", "secondary": "#ffffff"},
                "layout": "list"
            },
            "minimal": {
                "name": "Minimal Shop",
                "description": "Minimalist design",
                "colors": {"primary": "#ffffff", "secondary": "#000000"},
                "layout": "minimal"
            }
        }
    
    def create_shop(
        self,
        shop_name: str,
        template: str = "modern",
        products: Optional[List[Dict[str, Any]]] = None,
        payment_methods: Optional[List[str]] = None
    ) -> Dict[str, Any]:
        """
        Create a new e-commerce shop
        
        Args:
            shop_name: Shop name
            template: Template name (modern, classic, minimal)
            products: Optional initial products
            payment_methods: Optional payment methods
        
        Returns:
            Dictionary with shop creation result
        """
        try:
            shop_id = f"shop_{datetime.now().strftime('%Y%m%d_%H%M%S_%f')}"
            
            # Get template
            template_config = self._templates.get(template, self._templates["modern"])
            
            shop_config = {
                "shop_id": shop_id,
                "shop_name": shop_name,
                "template": template,
                "template_config": template_config,
                "products": products or [],
                "cart": [],
                "orders": [],
                "payment_methods": payment_methods or ["card", "paypal"],
                "created_at": datetime.now().isoformat(),
                "updated_at": datetime.now().isoformat()
            }
            
            self._shops[shop_id] = shop_config
            self._save_shops()
            
            return {
                "success": True,
                "message": f"Shop '{shop_name}' created successfully",
                "shop_id": shop_id,
                "shop_url": f"/shop/{shop_id}",
                "shop": shop_config
            }
        
        except Exception as e:
            return {
                "success": False,
                "error": str(e)
            }
    
    def add_product(
        self,
        shop_id: str,
        product: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Add product to shop"""
        try:
            shop = self._shops.get(shop_id)
            if not shop:
                return {
                    "success": False,
                    "error": f"Shop '{shop_id}' not found"
                }
            
            product_id = f"prod_{datetime.now().strftime('%Y%m%d_%H%M%S_%f')}"
            product_data = {
                "product_id": product_id,
                **product,
                "created_at": datetime.now().isoformat()
            }
            
            shop["products"].append(product_data)
            shop["updated_at"] = datetime.now().isoformat()
            self._save_shops()
            
            return {
                "success": True,
                "message": "Product added successfully",
                "product_id": product_id,
                "product": product_data
            }
        
        except Exception as e:
            return {
                "success": False,
                "error": str(e)
            }
    
    def add_to_cart(
        self,
        shop_id: str,
        product_id: str,
        quantity: int = 1
    ) -> Dict[str, Any]:
        """Add product to cart"""
        try:
            shop = self._shops.get(shop_id)
            if not shop:
                return {
                    "success": False,
                    "error": f"Shop '{shop_id}' not found"
                }
            
            # Find product
            product = None
            for p in shop["products"]:
                if p["product_id"] == product_id:
                    product = p
                    break
            
            if not product:
                return {
                    "success": False,
                    "error": f"Product '{product_id}' not found"
                }
            
            # Add to cart
            cart_item = {
                "product_id": product_id,
                "product_name": product.get("name", ""),
                "price": product.get("price", 0),
                "quantity": quantity,
                "added_at": datetime.now().isoformat()
            }
            
            shop["cart"].append(cart_item)
            shop["updated_at"] = datetime.now().isoformat()
            self._save_shops()
            
            return {
                "success": True,
                "message": "Product added to cart",
                "cart_item": cart_item
            }
        
        except Exception as e:
            return {
                "success": False,
                "error": str(e)
            }
    
    def create_order(
        self,
        shop_id: str,
        customer_info: Dict[str, Any],
        payment_method: str
    ) -> Dict[str, Any]:
        """Create an order"""
        try:
            shop = self._shops.get(shop_id)
            if not shop:
                return {
                    "success": False,
                    "error": f"Shop '{shop_id}' not found"
                }
            
            if not shop["cart"]:
                return {
                    "success": False,
                    "error": "Cart is empty"
                }
            
            # Calculate total
            total = sum(item["price"] * item["quantity"] for item in shop["cart"])
            
            order_id = f"order_{datetime.now().strftime('%Y%m%d_%H%M%S_%f')}"
            order = {
                "order_id": order_id,
                "shop_id": shop_id,
                "customer_info": customer_info,
                "items": shop["cart"].copy(),
                "total": total,
                "payment_method": payment_method,
                "status": "pending",
                "created_at": datetime.now().isoformat()
            }
            
            shop["orders"].append(order)
            shop["cart"] = []  # Clear cart
            shop["updated_at"] = datetime.now().isoformat()
            self._save_shops()
            
            return {
                "success": True,
                "message": "Order created successfully",
                "order_id": order_id,
                "order": order
            }
        
        except Exception as e:
            return {
                "success": False,
                "error": str(e)
            }
    
    def get_shop(self, shop_id: str) -> Optional[Dict[str, Any]]:
        """Get shop configuration"""
        return self._shops.get(shop_id)
    
    def list_shops(self) -> List[Dict[str, Any]]:
        """List all shops"""
        return [
            {
                "shop_id": shop_id,
                "shop_name": shop.get("shop_name", ""),
                "template": shop.get("template", ""),
                "product_count": len(shop.get("products", [])),
                "order_count": len(shop.get("orders", [])),
                "created_at": shop.get("created_at", "")
            }
            for shop_id, shop in self._shops.items()
        ]
    
    def get_templates(self) -> List[Dict[str, Any]]:
        """Get available templates"""
        return [
            {
                "id": template_id,
                **template_info
            }
            for template_id, template_info in self._templates.items()
        ]

