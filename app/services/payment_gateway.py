"""
Payment Gateway service - Universal payment gateway with crypto and card support
"""
import json
import secrets
from datetime import datetime
from pathlib import Path
from typing import Optional, Dict, Any, List
from app.core.config import settings


class PaymentGatewayService:
    """Service for payment processing"""
    
    def __init__(self):
        self.payments_dir = Path(settings.UPLOAD_DIR) / "payment_gateway"
        self.payments_dir.mkdir(parents=True, exist_ok=True)
        self.payments_file = self.payments_dir / "payments.json"
        self._payments = self._load_payments()
        self._supported_methods = ["card", "paypal", "crypto", "bank_transfer"]
        self._crypto_currencies = ["BTC", "ETH", "USDT", "USDC"]
    
    def _load_payments(self) -> Dict[str, Any]:
        """Load payment records from file"""
        if self.payments_file.exists():
            try:
                with open(self.payments_file, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except Exception:
                return {}
        return {}
    
    def _save_payments(self):
        """Save payment records to file"""
        try:
            with open(self.payments_file, 'w', encoding='utf-8') as f:
                json.dump(self._payments, f, indent=2, ensure_ascii=False)
        except Exception as e:
            print(f"Error saving payments: {e}")
    
    def process_payment(
        self,
        amount: float,
        currency: str,
        payment_method: str,
        payment_data: Dict[str, Any],
        order_id: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Process a payment
        
        Args:
            amount: Payment amount
            currency: Currency code (USD, EUR, etc.)
            payment_method: Payment method (card, paypal, crypto, etc.)
            payment_data: Payment method specific data
            order_id: Optional order ID
        
        Returns:
            Dictionary with payment result
        """
        try:
            payment_id = f"pay_{datetime.now().strftime('%Y%m%d_%H%M%S_%f')}"
            
            # Validate payment method
            if payment_method not in self._supported_methods:
                return {
                    "success": False,
                    "error": f"Unsupported payment method: {payment_method}"
                }
            
            # Process based on method
            if payment_method == "card":
                result = self._process_card_payment(amount, currency, payment_data)
            elif payment_method == "paypal":
                result = self._process_paypal_payment(amount, currency, payment_data)
            elif payment_method == "crypto":
                result = self._process_crypto_payment(amount, currency, payment_data)
            elif payment_method == "bank_transfer":
                result = self._process_bank_transfer(amount, currency, payment_data)
            else:
                result = {"success": False, "error": "Unknown payment method"}
            
            if result.get("success"):
                # Save payment record
                payment_record = {
                    "payment_id": payment_id,
                    "order_id": order_id,
                    "amount": amount,
                    "currency": currency,
                    "payment_method": payment_method,
                    "status": "completed",
                    "transaction_id": result.get("transaction_id", ""),
                    "created_at": datetime.now().isoformat()
                }
                
                self._payments[payment_id] = payment_record
                self._save_payments()
                
                return {
                    "success": True,
                    "message": "Payment processed successfully",
                    "payment_id": payment_id,
                    "transaction_id": result.get("transaction_id", ""),
                    "payment": payment_record
                }
            else:
                return result
        
        except Exception as e:
            return {
                "success": False,
                "error": str(e)
            }
    
    def _process_card_payment(
        self,
        amount: float,
        currency: str,
        payment_data: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Process card payment"""
        # Simplified card payment processing
        # In production, integrate with Stripe, Square, etc.
        card_number = payment_data.get("card_number", "")
        cvv = payment_data.get("cvv", "")
        expiry = payment_data.get("expiry", "")
        
        if not all([card_number, cvv, expiry]):
            return {
                "success": False,
                "error": "Missing card information"
            }
        
        # Simulate payment processing
        transaction_id = f"card_{secrets.token_hex(16)}"
        
        return {
            "success": True,
            "transaction_id": transaction_id,
            "message": "Card payment processed"
        }
    
    def _process_paypal_payment(
        self,
        amount: float,
        currency: str,
        payment_data: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Process PayPal payment"""
        # Simplified PayPal payment processing
        paypal_email = payment_data.get("email", "")
        
        if not paypal_email:
            return {
                "success": False,
                "error": "Missing PayPal email"
            }
        
        transaction_id = f"paypal_{secrets.token_hex(16)}"
        
        return {
            "success": True,
            "transaction_id": transaction_id,
            "message": "PayPal payment processed"
        }
    
    def _process_crypto_payment(
        self,
        amount: float,
        currency: str,
        payment_data: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Process cryptocurrency payment"""
        crypto_currency = payment_data.get("crypto_currency", "")
        wallet_address = payment_data.get("wallet_address", "")
        
        if crypto_currency not in self._crypto_currencies:
            return {
                "success": False,
                "error": f"Unsupported cryptocurrency: {crypto_currency}"
            }
        
        if not wallet_address:
            return {
                "success": False,
                "error": "Missing wallet address"
            }
        
        transaction_id = f"crypto_{crypto_currency}_{secrets.token_hex(16)}"
        
        return {
            "success": True,
            "transaction_id": transaction_id,
            "message": f"{crypto_currency} payment processed"
        }
    
    def _process_bank_transfer(
        self,
        amount: float,
        currency: str,
        payment_data: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Process bank transfer"""
        account_number = payment_data.get("account_number", "")
        routing_number = payment_data.get("routing_number", "")
        
        if not all([account_number, routing_number]):
            return {
                "success": False,
                "error": "Missing bank account information"
            }
        
        transaction_id = f"bank_{secrets.token_hex(16)}"
        
        return {
            "success": True,
            "transaction_id": transaction_id,
            "message": "Bank transfer initiated"
        }
    
    def get_payment(self, payment_id: str) -> Optional[Dict[str, Any]]:
        """Get payment information"""
        return self._payments.get(payment_id)
    
    def list_payments(
        self,
        order_id: Optional[str] = None,
        payment_method: Optional[str] = None
    ) -> List[Dict[str, Any]]:
        """List payments with optional filters"""
        payments = list(self._payments.values())
        
        if order_id:
            payments = [p for p in payments if p.get("order_id") == order_id]
        
        if payment_method:
            payments = [p for p in payments if p.get("payment_method") == payment_method]
        
        return payments
    
    def get_supported_methods(self) -> List[str]:
        """Get supported payment methods"""
        return self._supported_methods
    
    def get_crypto_currencies(self) -> List[str]:
        """Get supported cryptocurrencies"""
        return self._crypto_currencies

