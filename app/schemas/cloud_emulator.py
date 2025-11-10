"""
CloudEmulator Pydantic schemas
"""
from pydantic import BaseModel, Field
from typing import Optional, Dict, Any, List


class CloudEmulatorRequest(BaseModel):
    """Cloud emulator request schema"""
    service: str = Field(..., description="AWS service: S3, Lambda, DynamoDB, SQS, SNS")
    action: str = Field(..., description="Action to perform on the service")
    params: Optional[Dict[str, Any]] = Field(None, description="Action parameters")


class CloudEmulatorResponse(BaseModel):
    """Cloud emulator response schema"""
    success: bool
    message: Optional[str] = None
    error: Optional[str] = None
    data: Optional[Dict[str, Any]] = None


class S3CreateBucketRequest(BaseModel):
    """S3 create bucket request"""
    bucket_name: str = Field(..., description="Bucket name")
    region: str = Field("us-east-1", description="AWS region")


class S3UploadFileRequest(BaseModel):
    """S3 upload file request"""
    bucket_name: str = Field(..., description="Bucket name")
    key: str = Field(..., description="Object key (file path)")
    content: str = Field(..., description="File content")
    content_type: Optional[str] = Field(None, description="Content type (MIME type)")


class LambdaCreateFunctionRequest(BaseModel):
    """Lambda create function request"""
    function_name: str = Field(..., description="Function name")
    runtime: str = Field("python3.9", description="Runtime (python3.9, nodejs18.x, etc.)")
    handler: str = Field("lambda_function.handler", description="Handler function")
    code: str = Field(..., description="Function code")
    role: str = Field("arn:aws:iam::123456789012:role/lambda-role", description="IAM role ARN")


class LambdaInvokeRequest(BaseModel):
    """Lambda invoke request"""
    function_name: str = Field(..., description="Function name")
    payload: Optional[Dict[str, Any]] = Field(None, description="Function payload")


class DynamoDBCreateTableRequest(BaseModel):
    """DynamoDB create table request"""
    table_name: str = Field(..., description="Table name")
    key_schema: List[Dict[str, str]] = Field(..., description="Key schema")
    attribute_definitions: List[Dict[str, str]] = Field(..., description="Attribute definitions")


class SQSCreateQueueRequest(BaseModel):
    """SQS create queue request"""
    queue_name: str = Field(..., description="Queue name")


class SQSSendMessageRequest(BaseModel):
    """SQS send message request"""
    queue_url: str = Field(..., description="Queue URL")
    message_body: str = Field(..., description="Message body")
    attributes: Optional[Dict[str, Any]] = Field(None, description="Message attributes")


class SNSCreateTopicRequest(BaseModel):
    """SNS create topic request"""
    topic_name: str = Field(..., description="Topic name")

