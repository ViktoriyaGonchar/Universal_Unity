"""
Blockchain Explorer Pydantic schemas
"""
from pydantic import BaseModel, Field
from typing import Optional, Dict, Any, List


class RegisterNetworkRequest(BaseModel):
    """Register network request schema"""
    network_name: str = Field(..., description="Network name")
    network_type: str = Field(..., description="Network type: ethereum, polygon, bsc, etc.")
    rpc_url: str = Field(..., description="RPC endpoint URL")
    chain_id: Optional[int] = Field(None, description="Chain ID")


class TrackTransactionRequest(BaseModel):
    """Track transaction request schema"""
    network_id: str = Field(..., description="Network ID")
    tx_hash: str = Field(..., description="Transaction hash")
    from_address: str = Field(..., description="From address")
    to_address: str = Field(..., description="To address")
    value: str = Field(..., description="Transaction value")
    block_number: Optional[int] = Field(None, description="Block number")


class RegisterContractRequest(BaseModel):
    """Register smart contract request schema"""
    network_id: str = Field(..., description="Network ID")
    contract_address: str = Field(..., description="Contract address")
    contract_name: str = Field(..., description="Contract name")
    abi: Optional[List[Dict[str, Any]]] = Field(None, description="Contract ABI")
    source_code: Optional[str] = Field(None, description="Contract source code")


class NetworkInfo(BaseModel):
    """Network information schema"""
    network_id: str
    network_name: str
    network_type: str
    status: str
    block_height: int
    created_at: str

