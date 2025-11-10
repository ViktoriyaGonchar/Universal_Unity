"""
Blockchain Explorer service - Explorer for blockchain networks with transaction tracking and smart contracts
"""
import json
from datetime import datetime
from pathlib import Path
from typing import Optional, Dict, Any, List
from app.core.config import settings


class BlockchainExplorerService:
    """Service for blockchain exploration"""
    
    def __init__(self):
        self.blockchain_dir = Path(settings.UPLOAD_DIR) / "blockchain_explorer"
        self.blockchain_dir.mkdir(parents=True, exist_ok=True)
        self.networks_file = self.blockchain_dir / "networks.json"
        self.transactions_file = self.blockchain_dir / "transactions.json"
        self.contracts_file = self.blockchain_dir / "contracts.json"
        self._networks = self._load_networks()
        self._transactions = self._load_transactions()
        self._contracts = self._load_contracts()
    
    def _load_networks(self) -> Dict[str, Any]:
        """Load networks from file"""
        if self.networks_file.exists():
            try:
                with open(self.networks_file, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except Exception:
                return {}
        return {}
    
    def _save_networks(self):
        """Save networks to file"""
        try:
            with open(self.networks_file, 'w', encoding='utf-8') as f:
                json.dump(self._networks, f, indent=2, ensure_ascii=False)
        except Exception as e:
            print(f"Error saving networks: {e}")
    
    def _load_transactions(self) -> Dict[str, Any]:
        """Load transactions from file"""
        if self.transactions_file.exists():
            try:
                with open(self.transactions_file, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except Exception:
                return {}
        return {}
    
    def _save_transactions(self):
        """Save transactions to file"""
        try:
            with open(self.transactions_file, 'w', encoding='utf-8') as f:
                json.dump(self._transactions, f, indent=2, ensure_ascii=False)
        except Exception as e:
            print(f"Error saving transactions: {e}")
    
    def _load_contracts(self) -> Dict[str, Any]:
        """Load contracts from file"""
        if self.contracts_file.exists():
            try:
                with open(self.contracts_file, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except Exception:
                return {}
        return {}
    
    def _save_contracts(self):
        """Save contracts to file"""
        try:
            with open(self.contracts_file, 'w', encoding='utf-8') as f:
                json.dump(self._contracts, f, indent=2, ensure_ascii=False)
        except Exception as e:
            print(f"Error saving contracts: {e}")
    
    def register_network(
        self,
        network_name: str,
        network_type: str,
        rpc_url: str,
        chain_id: Optional[int] = None
    ) -> Dict[str, Any]:
        """
        Register a blockchain network
        
        Args:
            network_name: Network name
            network_type: Network type (ethereum, polygon, bsc, etc.)
            rpc_url: RPC endpoint URL
            chain_id: Optional chain ID
        
        Returns:
            Dictionary with network registration result
        """
        try:
            network_id = f"net_{datetime.now().strftime('%Y%m%d_%H%M%S_%f')}"
            
            network_data = {
                "network_id": network_id,
                "network_name": network_name,
                "network_type": network_type,
                "rpc_url": rpc_url,
                "chain_id": chain_id,
                "status": "connected",
                "block_height": 0,
                "created_at": datetime.now().isoformat()
            }
            
            self._networks[network_id] = network_data
            self._save_networks()
            
            return {
                "success": True,
                "message": f"Network '{network_name}' registered successfully",
                "network_id": network_id,
                "network": network_data
            }
        
        except Exception as e:
            return {
                "success": False,
                "error": str(e)
            }
    
    def track_transaction(
        self,
        network_id: str,
        tx_hash: str,
        from_address: str,
        to_address: str,
        value: str,
        block_number: Optional[int] = None
    ) -> Dict[str, Any]:
        """Track a transaction"""
        try:
            transaction_id = f"tx_{datetime.now().strftime('%Y%m%d_%H%M%S_%f')}"
            
            transaction_data = {
                "transaction_id": transaction_id,
                "network_id": network_id,
                "tx_hash": tx_hash,
                "from_address": from_address,
                "to_address": to_address,
                "value": value,
                "block_number": block_number,
                "status": "pending",
                "timestamp": datetime.now().isoformat()
            }
            
            if network_id not in self._transactions:
                self._transactions[network_id] = []
            
            self._transactions[network_id].append(transaction_data)
            self._save_transactions()
            
            return {
                "success": True,
                "message": "Transaction tracked successfully",
                "transaction_id": transaction_id,
                "transaction": transaction_data
            }
        
        except Exception as e:
            return {
                "success": False,
                "error": str(e)
            }
    
    def register_smart_contract(
        self,
        network_id: str,
        contract_address: str,
        contract_name: str,
        abi: Optional[List[Dict[str, Any]]] = None,
        source_code: Optional[str] = None
    ) -> Dict[str, Any]:
        """Register a smart contract"""
        try:
            contract_id = f"contract_{datetime.now().strftime('%Y%m%d_%H%M%S_%f')}"
            
            contract_data = {
                "contract_id": contract_id,
                "network_id": network_id,
                "contract_address": contract_address,
                "contract_name": contract_name,
                "abi": abi or [],
                "source_code": source_code,
                "created_at": datetime.now().isoformat()
            }
            
            self._contracts[contract_id] = contract_data
            self._save_contracts()
            
            return {
                "success": True,
                "message": f"Smart contract '{contract_name}' registered successfully",
                "contract_id": contract_id,
                "contract": contract_data
            }
        
        except Exception as e:
            return {
                "success": False,
                "error": str(e)
            }
    
    def get_transaction(self, network_id: str, tx_hash: str) -> Optional[Dict[str, Any]]:
        """Get transaction by hash"""
        transactions = self._transactions.get(network_id, [])
        for tx in transactions:
            if tx.get("tx_hash") == tx_hash:
                return tx
        return None
    
    def get_contract_transactions(
        self,
        network_id: str,
        contract_address: str
    ) -> List[Dict[str, Any]]:
        """Get transactions for a contract"""
        transactions = self._transactions.get(network_id, [])
        return [
            tx for tx in transactions
            if tx.get("to_address") == contract_address or tx.get("from_address") == contract_address
        ]
    
    def list_networks(self) -> List[Dict[str, Any]]:
        """List all networks"""
        return [
            {
                "network_id": network["network_id"],
                "network_name": network.get("network_name", ""),
                "network_type": network.get("network_type", ""),
                "status": network.get("status", ""),
                "block_height": network.get("block_height", 0),
                "created_at": network.get("created_at", "")
            }
            for network in self._networks.values()
        ]
    
    def get_network_stats(self, network_id: str) -> Dict[str, Any]:
        """Get network statistics"""
        network = self._networks.get(network_id)
        if not network:
            return {
                "success": False,
                "error": f"Network '{network_id}' not found"
            }
        
        transactions = self._transactions.get(network_id, [])
        contracts = [c for c in self._contracts.values() if c.get("network_id") == network_id]
        
        return {
            "success": True,
            "network_id": network_id,
            "network_name": network.get("network_name", ""),
            "stats": {
                "total_transactions": len(transactions),
                "total_contracts": len(contracts),
                "block_height": network.get("block_height", 0)
            }
        }

