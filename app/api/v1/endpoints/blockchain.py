"""
Blockchain endpoints
"""
from fastapi import APIRouter, HTTPException
from typing import Optional, Dict, Any
from app.schemas.blockchain import (
    RegisterNetworkRequest,
    TrackTransactionRequest,
    RegisterContractRequest,
    NetworkInfo
)
from app.services.blockchain_explorer import BlockchainExplorerService
import logging

router = APIRouter()
logger = logging.getLogger(__name__)

# Initialize service
blockchain_explorer_service = BlockchainExplorerService()


# Blockchain Explorer
@router.post("/blockchain-explorer/networks/register")
async def blockchain_explorer_register_network(request: RegisterNetworkRequest):
    """
    Blockchain Explorer - Register a blockchain network
    
    Register networks with:
    - RPC connection
    - Transaction tracking
    - Smart contract monitoring
    """
    try:
        result = blockchain_explorer_service.register_network(
            network_name=request.network_name,
            network_type=request.network_type,
            rpc_url=request.rpc_url,
            chain_id=request.chain_id
        )
        
        if result.get("success"):
            return result
        else:
            raise HTTPException(
                status_code=400,
                detail=result.get("error", "Failed to register network")
            )
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Network registration error: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"Failed to register network: {str(e)}"
        )


@router.get("/blockchain-explorer/networks", response_model=List[NetworkInfo])
async def blockchain_explorer_networks():
    """List all registered networks"""
    try:
        networks = blockchain_explorer_service.list_networks()
        return [NetworkInfo(**network) for network in networks]
    except Exception as e:
        logger.error(f"Error listing networks: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"Failed to list networks: {str(e)}"
        )


@router.get("/blockchain-explorer/networks/{network_id}/stats")
async def blockchain_explorer_network_stats(network_id: str):
    """Get network statistics"""
    try:
        result = blockchain_explorer_service.get_network_stats(network_id)
        
        if result.get("success"):
            return result
        else:
            raise HTTPException(
                status_code=400,
                detail=result.get("error", "Failed to get stats")
            )
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Stats error: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"Failed to get stats: {str(e)}"
        )


@router.post("/blockchain-explorer/transactions/track")
async def blockchain_explorer_track_transaction(request: TrackTransactionRequest):
    """Track a transaction"""
    try:
        result = blockchain_explorer_service.track_transaction(
            network_id=request.network_id,
            tx_hash=request.tx_hash,
            from_address=request.from_address,
            to_address=request.to_address,
            value=request.value,
            block_number=request.block_number
        )
        
        if result.get("success"):
            return result
        else:
            raise HTTPException(
                status_code=400,
                detail=result.get("error", "Failed to track transaction")
            )
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Transaction tracking error: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"Failed to track transaction: {str(e)}"
        )


@router.get("/blockchain-explorer/transactions/{network_id}/{tx_hash}")
async def blockchain_explorer_get_transaction(network_id: str, tx_hash: str):
    """Get transaction by hash"""
    try:
        transaction = blockchain_explorer_service.get_transaction(network_id, tx_hash)
        if transaction:
            return {
                "status": "success",
                "transaction": transaction
            }
        else:
            raise HTTPException(
                status_code=404,
                detail="Transaction not found"
            )
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting transaction: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"Failed to get transaction: {str(e)}"
        )


@router.post("/blockchain-explorer/contracts/register")
async def blockchain_explorer_register_contract(request: RegisterContractRequest):
    """Register a smart contract"""
    try:
        result = blockchain_explorer_service.register_smart_contract(
            network_id=request.network_id,
            contract_address=request.contract_address,
            contract_name=request.contract_name,
            abi=request.abi,
            source_code=request.source_code
        )
        
        if result.get("success"):
            return result
        else:
            raise HTTPException(
                status_code=400,
                detail=result.get("error", "Failed to register contract")
            )
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Contract registration error: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"Failed to register contract: {str(e)}"
        )


@router.get("/blockchain-explorer/contracts/{network_id}/{contract_address}/transactions")
async def blockchain_explorer_contract_transactions(network_id: str, contract_address: str):
    """Get transactions for a contract"""
    try:
        transactions = blockchain_explorer_service.get_contract_transactions(
            network_id,
            contract_address
        )
        return {
            "status": "success",
            "transactions": transactions,
            "count": len(transactions)
        }
    except Exception as e:
        logger.error(f"Error getting contract transactions: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"Failed to get contract transactions: {str(e)}"
        )
