"""
CloudEmulator service - Local AWS service emulation for development and testing
"""
import json
import os
from datetime import datetime
from pathlib import Path
from typing import Optional, Dict, Any, List
import boto3
from moto import mock_s3, mock_lambda, mock_dynamodb, mock_sqs, mock_sns
from moto.core import DEFAULT_ACCOUNT_ID
from app.core.config import settings


class CloudEmulatorService:
    """Service for emulating AWS cloud services locally"""
    
    def __init__(self):
        self.data_dir = Path(settings.UPLOAD_DIR) / "cloud_emulator"
        self.data_dir.mkdir(parents=True, exist_ok=True)
        self.state_file = self.data_dir / "state.json"
        self._state = self._load_state()
        
        # AWS credentials for local emulation
        os.environ['AWS_ACCESS_KEY_ID'] = 'testing'
        os.environ['AWS_SECRET_ACCESS_KEY'] = 'testing'
        os.environ['AWS_SECURITY_TOKEN'] = 'testing'
        os.environ['AWS_SESSION_TOKEN'] = 'testing'
        os.environ['AWS_DEFAULT_REGION'] = 'us-east-1'
    
    def _load_state(self) -> Dict[str, Any]:
        """Load emulator state from file"""
        if self.state_file.exists():
            try:
                with open(self.state_file, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except Exception:
                return {}
        return {}
    
    def _save_state(self):
        """Save emulator state to file"""
        try:
            with open(self.state_file, 'w', encoding='utf-8') as f:
                json.dump(self._state, f, indent=2, ensure_ascii=False)
        except Exception as e:
            print(f"Error saving state: {e}")
    
    def _get_service_state(self, service: str) -> Dict[str, Any]:
        """Get state for a specific service"""
        if service not in self._state:
            self._state[service] = {}
        return self._state[service]
    
    # S3 Operations
    @mock_s3
    def s3_create_bucket(self, bucket_name: str, region: str = "us-east-1") -> Dict[str, Any]:
        """Create an S3 bucket"""
        try:
            s3_client = boto3.client('s3', region_name=region)
            s3_client.create_bucket(Bucket=bucket_name)
            
            state = self._get_service_state("s3")
            if "buckets" not in state:
                state["buckets"] = []
            state["buckets"].append({
                "name": bucket_name,
                "region": region,
                "created_at": datetime.now().isoformat()
            })
            self._save_state()
            
            return {
                "success": True,
                "message": f"Bucket '{bucket_name}' created successfully",
                "bucket_name": bucket_name,
                "region": region
            }
        except Exception as e:
            return {
                "success": False,
                "error": str(e)
            }
    
    @mock_s3
    def s3_list_buckets(self) -> Dict[str, Any]:
        """List all S3 buckets"""
        try:
            s3_client = boto3.client('s3')
            response = s3_client.list_buckets()
            
            buckets = [{"name": b["Name"], "created": b["CreationDate"].isoformat()} 
                      for b in response.get("Buckets", [])]
            
            return {
                "success": True,
                "buckets": buckets,
                "count": len(buckets)
            }
        except Exception as e:
            return {
                "success": False,
                "error": str(e),
                "buckets": []
            }
    
    @mock_s3
    def s3_upload_file(self, bucket_name: str, key: str, content: str, 
                      content_type: Optional[str] = None) -> Dict[str, Any]:
        """Upload a file to S3"""
        try:
            s3_client = boto3.client('s3')
            extra_args = {}
            if content_type:
                extra_args['ContentType'] = content_type
            
            s3_client.put_object(
                Bucket=bucket_name,
                Key=key,
                Body=content.encode('utf-8'),
                **extra_args
            )
            
            return {
                "success": True,
                "message": f"File '{key}' uploaded to bucket '{bucket_name}'",
                "bucket": bucket_name,
                "key": key
            }
        except Exception as e:
            return {
                "success": False,
                "error": str(e)
            }
    
    @mock_s3
    def s3_list_objects(self, bucket_name: str, prefix: Optional[str] = None) -> Dict[str, Any]:
        """List objects in S3 bucket"""
        try:
            s3_client = boto3.client('s3')
            params = {"Bucket": bucket_name}
            if prefix:
                params["Prefix"] = prefix
            
            response = s3_client.list_objects_v2(**params)
            
            objects = []
            if "Contents" in response:
                for obj in response["Contents"]:
                    objects.append({
                        "key": obj["Key"],
                        "size": obj["Size"],
                        "last_modified": obj["LastModified"].isoformat()
                    })
            
            return {
                "success": True,
                "objects": objects,
                "count": len(objects),
                "bucket": bucket_name
            }
        except Exception as e:
            return {
                "success": False,
                "error": str(e),
                "objects": []
            }
    
    # Lambda Operations
    @mock_lambda
    def lambda_create_function(self, function_name: str, runtime: str, 
                               handler: str, code: str, role: str = "arn:aws:iam::123456789012:role/lambda-role") -> Dict[str, Any]:
        """Create a Lambda function"""
        try:
            lambda_client = boto3.client('lambda', region_name='us-east-1')
            
            # Create a simple zip file with the code
            import zipfile
            import io
            zip_buffer = io.BytesIO()
            with zipfile.ZipFile(zip_buffer, 'w', zipfile.ZIP_DEFLATED) as zip_file:
                zip_file.writestr('lambda_function.py', code)
            zip_buffer.seek(0)
            
            lambda_client.create_function(
                FunctionName=function_name,
                Runtime=runtime,
                Role=role,
                Handler=handler,
                Code={'ZipFile': zip_buffer.read()},
                Description=f'Function created by CloudEmulator at {datetime.now().isoformat()}'
            )
            
            state = self._get_service_state("lambda")
            if "functions" not in state:
                state["functions"] = []
            state["functions"].append({
                "name": function_name,
                "runtime": runtime,
                "handler": handler,
                "created_at": datetime.now().isoformat()
            })
            self._save_state()
            
            return {
                "success": True,
                "message": f"Lambda function '{function_name}' created successfully",
                "function_name": function_name
            }
        except Exception as e:
            return {
                "success": False,
                "error": str(e)
            }
    
    @mock_lambda
    def lambda_list_functions(self) -> Dict[str, Any]:
        """List all Lambda functions"""
        try:
            lambda_client = boto3.client('lambda', region_name='us-east-1')
            response = lambda_client.list_functions()
            
            functions = []
            for func in response.get("Functions", []):
                functions.append({
                    "name": func["FunctionName"],
                    "runtime": func["Runtime"],
                    "handler": func["Handler"],
                    "created": func["LastModified"]
                })
            
            return {
                "success": True,
                "functions": functions,
                "count": len(functions)
            }
        except Exception as e:
            return {
                "success": False,
                "error": str(e),
                "functions": []
            }
    
    @mock_lambda
    def lambda_invoke(self, function_name: str, payload: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """Invoke a Lambda function"""
        try:
            lambda_client = boto3.client('lambda', region_name='us-east-1')
            
            payload_str = json.dumps(payload) if payload else "{}"
            
            response = lambda_client.invoke(
                FunctionName=function_name,
                Payload=payload_str.encode('utf-8')
            )
            
            response_payload = json.loads(response['Payload'].read())
            
            return {
                "success": True,
                "status_code": response['StatusCode'],
                "response": response_payload,
                "function_name": function_name
            }
        except Exception as e:
            return {
                "success": False,
                "error": str(e)
            }
    
    # DynamoDB Operations
    @mock_dynamodb
    def dynamodb_create_table(self, table_name: str, key_schema: List[Dict[str, str]], 
                             attribute_definitions: List[Dict[str, str]]) -> Dict[str, Any]:
        """Create a DynamoDB table"""
        try:
            dynamodb = boto3.resource('dynamodb', region_name='us-east-1')
            
            table = dynamodb.create_table(
                TableName=table_name,
                KeySchema=key_schema,
                AttributeDefinitions=attribute_definitions,
                BillingMode='PAY_PER_REQUEST'
            )
            
            state = self._get_service_state("dynamodb")
            if "tables" not in state:
                state["tables"] = []
            state["tables"].append({
                "name": table_name,
                "key_schema": key_schema,
                "created_at": datetime.now().isoformat()
            })
            self._save_state()
            
            return {
                "success": True,
                "message": f"Table '{table_name}' created successfully",
                "table_name": table_name
            }
        except Exception as e:
            return {
                "success": False,
                "error": str(e)
            }
    
    @mock_dynamodb
    def dynamodb_list_tables(self) -> Dict[str, Any]:
        """List all DynamoDB tables"""
        try:
            dynamodb = boto3.client('dynamodb', region_name='us-east-1')
            response = dynamodb.list_tables()
            
            return {
                "success": True,
                "tables": response.get("TableNames", []),
                "count": len(response.get("TableNames", []))
            }
        except Exception as e:
            return {
                "success": False,
                "error": str(e),
                "tables": []
            }
    
    # SQS Operations
    @mock_sqs
    def sqs_create_queue(self, queue_name: str) -> Dict[str, Any]:
        """Create an SQS queue"""
        try:
            sqs = boto3.resource('sqs', region_name='us-east-1')
            queue = sqs.create_queue(QueueName=queue_name)
            
            state = self._get_service_state("sqs")
            if "queues" not in state:
                state["queues"] = []
            state["queues"].append({
                "name": queue_name,
                "url": queue.url,
                "created_at": datetime.now().isoformat()
            })
            self._save_state()
            
            return {
                "success": True,
                "message": f"Queue '{queue_name}' created successfully",
                "queue_name": queue_name,
                "queue_url": queue.url
            }
        except Exception as e:
            return {
                "success": False,
                "error": str(e)
            }
    
    @mock_sqs
    def sqs_list_queues(self) -> Dict[str, Any]:
        """List all SQS queues"""
        try:
            sqs = boto3.client('sqs', region_name='us-east-1')
            response = sqs.list_queues()
            
            queues = []
            for queue_url in response.get("QueueUrls", []):
                queue_name = queue_url.split("/")[-1]
                queues.append({
                    "name": queue_name,
                    "url": queue_url
                })
            
            return {
                "success": True,
                "queues": queues,
                "count": len(queues)
            }
        except Exception as e:
            return {
                "success": False,
                "error": str(e),
                "queues": []
            }
    
    @mock_sqs
    def sqs_send_message(self, queue_url: str, message_body: str, 
                        attributes: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """Send a message to SQS queue"""
        try:
            sqs = boto3.client('sqs', region_name='us-east-1')
            
            message_attributes = {}
            if attributes:
                for key, value in attributes.items():
                    message_attributes[key] = {
                        'StringValue': str(value),
                        'DataType': 'String'
                    }
            
            response = sqs.send_message(
                QueueUrl=queue_url,
                MessageBody=message_body,
                MessageAttributes=message_attributes if message_attributes else None
            )
            
            return {
                "success": True,
                "message": "Message sent successfully",
                "message_id": response['MessageId'],
                "queue_url": queue_url
            }
        except Exception as e:
            return {
                "success": False,
                "error": str(e)
            }
    
    # SNS Operations
    @mock_sns
    def sns_create_topic(self, topic_name: str) -> Dict[str, Any]:
        """Create an SNS topic"""
        try:
            sns = boto3.client('sns', region_name='us-east-1')
            response = sns.create_topic(Name=topic_name)
            
            state = self._get_service_state("sns")
            if "topics" not in state:
                state["topics"] = []
            state["topics"].append({
                "name": topic_name,
                "arn": response['TopicArn'],
                "created_at": datetime.now().isoformat()
            })
            self._save_state()
            
            return {
                "success": True,
                "message": f"Topic '{topic_name}' created successfully",
                "topic_name": topic_name,
                "topic_arn": response['TopicArn']
            }
        except Exception as e:
            return {
                "success": False,
                "error": str(e)
            }
    
    @mock_sns
    def sns_list_topics(self) -> Dict[str, Any]:
        """List all SNS topics"""
        try:
            sns = boto3.client('sns', region_name='us-east-1')
            response = sns.list_topics()
            
            topics = []
            for topic in response.get("Topics", []):
                topic_name = topic['TopicArn'].split(":")[-1]
                topics.append({
                    "name": topic_name,
                    "arn": topic['TopicArn']
                })
            
            return {
                "success": True,
                "topics": topics,
                "count": len(topics)
            }
        except Exception as e:
            return {
                "success": False,
                "error": str(e),
                "topics": []
            }
    
    def execute_action(self, service: str, action: str, params: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """Execute an action on a cloud service"""
        params = params or {}
        
        try:
            # S3 actions
            if service.upper() == "S3":
                if action == "create_bucket":
                    return self.s3_create_bucket(
                        bucket_name=params.get("bucket_name", ""),
                        region=params.get("region", "us-east-1")
                    )
                elif action == "list_buckets":
                    return self.s3_list_buckets()
                elif action == "upload_file":
                    return self.s3_upload_file(
                        bucket_name=params.get("bucket_name", ""),
                        key=params.get("key", ""),
                        content=params.get("content", ""),
                        content_type=params.get("content_type")
                    )
                elif action == "list_objects":
                    return self.s3_list_objects(
                        bucket_name=params.get("bucket_name", ""),
                        prefix=params.get("prefix")
                    )
            
            # Lambda actions
            elif service.upper() == "LAMBDA":
                if action == "create_function":
                    return self.lambda_create_function(
                        function_name=params.get("function_name", ""),
                        runtime=params.get("runtime", "python3.9"),
                        handler=params.get("handler", "lambda_function.handler"),
                        code=params.get("code", ""),
                        role=params.get("role", "arn:aws:iam::123456789012:role/lambda-role")
                    )
                elif action == "list_functions":
                    return self.lambda_list_functions()
                elif action == "invoke":
                    return self.lambda_invoke(
                        function_name=params.get("function_name", ""),
                        payload=params.get("payload")
                    )
            
            # DynamoDB actions
            elif service.upper() == "DYNAMODB":
                if action == "create_table":
                    return self.dynamodb_create_table(
                        table_name=params.get("table_name", ""),
                        key_schema=params.get("key_schema", []),
                        attribute_definitions=params.get("attribute_definitions", [])
                    )
                elif action == "list_tables":
                    return self.dynamodb_list_tables()
            
            # SQS actions
            elif service.upper() == "SQS":
                if action == "create_queue":
                    return self.sqs_create_queue(
                        queue_name=params.get("queue_name", "")
                    )
                elif action == "list_queues":
                    return self.sqs_list_queues()
                elif action == "send_message":
                    return self.sqs_send_message(
                        queue_url=params.get("queue_url", ""),
                        message_body=params.get("message_body", ""),
                        attributes=params.get("attributes")
                    )
            
            # SNS actions
            elif service.upper() == "SNS":
                if action == "create_topic":
                    return self.sns_create_topic(
                        topic_name=params.get("topic_name", "")
                    )
                elif action == "list_topics":
                    return self.sns_list_topics()
            
            return {
                "success": False,
                "error": f"Unknown service '{service}' or action '{action}'"
            }
        
        except Exception as e:
            return {
                "success": False,
                "error": f"Error executing action: {str(e)}"
            }
    
    def get_available_services(self) -> List[str]:
        """Get list of available services"""
        return ["S3", "Lambda", "DynamoDB", "SQS", "SNS"]
    
    def get_service_actions(self, service: str) -> List[str]:
        """Get available actions for a service"""
        actions_map = {
            "S3": ["create_bucket", "list_buckets", "upload_file", "list_objects"],
            "Lambda": ["create_function", "list_functions", "invoke"],
            "DynamoDB": ["create_table", "list_tables"],
            "SQS": ["create_queue", "list_queues", "send_message"],
            "SNS": ["create_topic", "list_topics"]
        }
        return actions_map.get(service.upper(), [])

