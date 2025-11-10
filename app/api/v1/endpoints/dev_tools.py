"""
Development Tools endpoints
"""
from fastapi import APIRouter, HTTPException
from typing import Optional
from app.schemas.browser_automator import BrowserTestRequest, BrowserTestResponse
from app.services.browser_automator import BrowserAutomatorService
import logging

router = APIRouter()
logger = logging.getLogger(__name__)

# Initialize service
browser_automator_service = BrowserAutomatorService()


@router.post("/browser-automator/test", response_model=BrowserTestResponse)
async def browser_automator_test(request: BrowserTestRequest):
    """
    BrowserAutomator - Automated web testing with screenshots and PDF reports
    
    Performs automated browser testing with the following features:
    - Navigate to URL
    - Perform custom actions (click, type, wait, etc.)
    - Take screenshots
    - Generate PDF reports
    """
    try:
        # Convert actions to dict format if needed
        actions = None
        if request.actions:
            actions = [action.model_dump() for action in request.actions]
        
        # Run the test
        result = await browser_automator_service.run_test(
            url=str(request.url),
            actions=actions,
            screenshot=request.screenshot,
            pdf_report=request.pdf_report,
            viewport_width=request.viewport_width,
            viewport_height=request.viewport_height,
            timeout=request.timeout
        )
        
        # Add URLs for accessing files
        if result.get("screenshot_path"):
            result["screenshot_url"] = browser_automator_service.get_screenshot_url(
                result["screenshot_path"]
            )
        
        if result.get("pdf_path"):
            result["pdf_url"] = browser_automator_service.get_pdf_url(
                result["pdf_path"]
            )
        
        return BrowserTestResponse(**result)
    
    except Exception as e:
        logger.error(f"Browser automation error: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"Browser automation failed: {str(e)}"
        )


# APITester Pro
from app.schemas.api_tester import (
    RESTTestRequest,
    RESTTestResponse,
    GraphQLTestRequest,
    GraphQLTestResponse,
    WebSocketTestRequest,
    WebSocketTestResponse,
    APITestRequest,
    CollectionRequest,
    HistoryFilter
)
from app.services.api_tester import APITesterService

# Initialize service
api_tester_service = APITesterService()


@router.post("/api-tester/test/rest", response_model=RESTTestResponse)
async def api_tester_test_rest(request: RESTTestRequest):
    """
    APITester Pro - Test REST API
    
    Test REST API endpoints with support for:
    - GET, POST, PUT, DELETE, PATCH methods
    - Custom headers
    - Request body (JSON)
    - Query parameters
    """
    try:
        result = await api_tester_service.test_rest_api(
            method=request.method,
            url=str(request.url),
            headers=request.headers,
            body=request.body,
            params=request.params,
            timeout=request.timeout
        )
        return RESTTestResponse(**result)
    except Exception as e:
        logger.error(f"REST API test error: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"REST API test failed: {str(e)}"
        )


@router.post("/api-tester/test/graphql", response_model=GraphQLTestResponse)
async def api_tester_test_graphql(request: GraphQLTestRequest):
    """
    APITester Pro - Test GraphQL API
    
    Test GraphQL endpoints with:
    - Query execution
    - Variables support
    - Custom headers
    """
    try:
        result = await api_tester_service.test_graphql(
            url=str(request.url),
            query=request.query,
            variables=request.variables,
            headers=request.headers,
            timeout=request.timeout
        )
        return GraphQLTestResponse(**result)
    except Exception as e:
        logger.error(f"GraphQL API test error: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"GraphQL API test failed: {str(e)}"
        )


@router.post("/api-tester/test/websocket", response_model=WebSocketTestResponse)
async def api_tester_test_websocket(request: WebSocketTestRequest):
    """
    APITester Pro - Test WebSocket API
    
    Test WebSocket connections with:
    - Message sending
    - Response receiving
    - Custom headers
    """
    try:
        result = await api_tester_service.test_websocket(
            url=request.url,
            message=request.message,
            headers=request.headers,
            timeout=request.timeout,
            wait_for_response=request.wait_for_response
        )
        return WebSocketTestResponse(**result)
    except Exception as e:
        logger.error(f"WebSocket API test error: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"WebSocket API test failed: {str(e)}"
        )


@router.post("/api-tester/test")
async def api_tester_test(request: APITestRequest):
    """
    APITester Pro - Test API (generic endpoint for backward compatibility)
    
    Automatically routes to REST, GraphQL or WebSocket based on api_type
    """
    try:
        if request.api_type.upper() == "GRAPHQL":
            # For GraphQL, body should contain query
            if not request.body or "query" not in request.body:
                raise HTTPException(
                    status_code=400,
                    detail="GraphQL requires 'query' in body"
                )
            result = await api_tester_service.test_graphql(
                url=request.url,
                query=request.body.get("query", ""),
                variables=request.body.get("variables"),
                headers=request.headers
            )
            return result
        
        elif request.api_type.upper() == "WEBSOCKET":
            # For WebSocket, body should contain message
            message = request.body.get("message", "") if request.body else ""
            if not message:
                raise HTTPException(
                    status_code=400,
                    detail="WebSocket requires 'message' in body"
                )
            result = await api_tester_service.test_websocket(
                url=request.url,
                message=message,
                headers=request.headers
            )
            return result
        
        else:
            # Default to REST
            result = await api_tester_service.test_rest_api(
                method=request.method,
                url=request.url,
                headers=request.headers,
                body=request.body
            )
            return result
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"API test error: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"API test failed: {str(e)}"
        )


@router.get("/api-tester/history")
async def api_tester_history(
    limit: int = 50,
    api_type: Optional[str] = None,
    method: Optional[str] = None
):
    """
    Get API test history
    
    Returns history of API test requests with optional filtering
    """
    try:
        history = api_tester_service.get_history(
            limit=limit,
            api_type=api_type,
            method=method
        )
        return {
            "status": "success",
            "count": len(history),
            "history": history
        }
    except Exception as e:
        logger.error(f"Error getting history: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"Failed to get history: {str(e)}"
        )


@router.post("/api-tester/collections")
async def api_tester_save_collection(request: CollectionRequest):
    """Save a collection of API requests"""
    try:
        success = api_tester_service.save_collection(
            name=request.name,
            requests=request.requests
        )
        if success:
            return {
                "status": "success",
                "message": f"Collection '{request.name}' saved successfully"
            }
        else:
            raise HTTPException(
                status_code=500,
                detail="Failed to save collection"
            )
    except Exception as e:
        logger.error(f"Error saving collection: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"Failed to save collection: {str(e)}"
        )


@router.get("/api-tester/collections")
async def api_tester_list_collections():
    """List all saved collections"""
    try:
        collections = api_tester_service.list_collections()
        return {
            "status": "success",
            "collections": collections,
            "count": len(collections)
        }
    except Exception as e:
        logger.error(f"Error listing collections: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"Failed to list collections: {str(e)}"
        )


@router.get("/api-tester/collections/{name}")
async def api_tester_load_collection(name: str):
    """Load a saved collection"""
    try:
        collection = api_tester_service.load_collection(name)
        if collection:
            return {
                "status": "success",
                "collection": collection
            }
        else:
            raise HTTPException(
                status_code=404,
                detail=f"Collection '{name}' not found"
            )
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error loading collection: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"Failed to load collection: {str(e)}"
        )


# CloudEmulator
from app.schemas.cloud_emulator import (
    CloudEmulatorRequest,
    CloudEmulatorResponse,
    S3CreateBucketRequest,
    S3UploadFileRequest,
    LambdaCreateFunctionRequest,
    LambdaInvokeRequest,
    DynamoDBCreateTableRequest,
    SQSCreateQueueRequest,
    SQSSendMessageRequest,
    SNSCreateTopicRequest
)
from app.services.cloud_emulator import CloudEmulatorService

# Initialize service
cloud_emulator_service = CloudEmulatorService()


@router.post("/cloud-emulator/execute", response_model=CloudEmulatorResponse)
async def cloud_emulator_execute(request: CloudEmulatorRequest):
    """
    CloudEmulator - Local AWS service emulation
    
    Execute actions on emulated AWS services:
    - S3: create_bucket, list_buckets, upload_file, list_objects
    - Lambda: create_function, list_functions, invoke
    - DynamoDB: create_table, list_tables
    - SQS: create_queue, list_queues, send_message
    - SNS: create_topic, list_topics
    """
    try:
        result = cloud_emulator_service.execute_action(
            service=request.service,
            action=request.action,
            params=request.params
        )
        
        response = CloudEmulatorResponse(
            success=result.get("success", False),
            message=result.get("message"),
            error=result.get("error"),
            data={k: v for k, v in result.items() if k not in ["success", "message", "error"]}
        )
        
        return response
    
    except Exception as e:
        logger.error(f"Cloud emulator error: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"Cloud emulator failed: {str(e)}"
        )


@router.get("/cloud-emulator/services")
async def cloud_emulator_services():
    """Get available cloud services"""
    try:
        services = cloud_emulator_service.get_available_services()
        return {
            "status": "success",
            "services": services,
            "count": len(services)
        }
    except Exception as e:
        logger.error(f"Error getting services: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"Failed to get services: {str(e)}"
        )


@router.get("/cloud-emulator/services/{service}/actions")
async def cloud_emulator_service_actions(service: str):
    """Get available actions for a specific service"""
    try:
        actions = cloud_emulator_service.get_service_actions(service)
        return {
            "status": "success",
            "service": service,
            "actions": actions,
            "count": len(actions)
        }
    except Exception as e:
        logger.error(f"Error getting actions: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"Failed to get actions: {str(e)}"
        )


# Convenience endpoints for common operations

@router.post("/cloud-emulator/s3/buckets")
async def s3_create_bucket(request: S3CreateBucketRequest):
    """Create an S3 bucket"""
    result = cloud_emulator_service.s3_create_bucket(
        bucket_name=request.bucket_name,
        region=request.region
    )
    return result


@router.get("/cloud-emulator/s3/buckets")
async def s3_list_buckets():
    """List all S3 buckets"""
    result = cloud_emulator_service.s3_list_buckets()
    return result


@router.post("/cloud-emulator/s3/upload")
async def s3_upload_file(request: S3UploadFileRequest):
    """Upload a file to S3"""
    result = cloud_emulator_service.s3_upload_file(
        bucket_name=request.bucket_name,
        key=request.key,
        content=request.content,
        content_type=request.content_type
    )
    return result


@router.post("/cloud-emulator/lambda/functions")
async def lambda_create_function(request: LambdaCreateFunctionRequest):
    """Create a Lambda function"""
    result = cloud_emulator_service.lambda_create_function(
        function_name=request.function_name,
        runtime=request.runtime,
        handler=request.handler,
        code=request.code,
        role=request.role
    )
    return result


@router.get("/cloud-emulator/lambda/functions")
async def lambda_list_functions():
    """List all Lambda functions"""
    result = cloud_emulator_service.lambda_list_functions()
    return result


@router.post("/cloud-emulator/lambda/invoke")
async def lambda_invoke(request: LambdaInvokeRequest):
    """Invoke a Lambda function"""
    result = cloud_emulator_service.lambda_invoke(
        function_name=request.function_name,
        payload=request.payload
    )
    return result

