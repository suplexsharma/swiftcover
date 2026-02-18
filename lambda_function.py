"""
AWS Lambda handler for Swift Cover Claims API
This adapter wraps the FastAPI app for AWS Lambda + API Gateway
"""

import json
import base64
from mangum import Mangum
from api.main import app

# Create Lambda handler using Mangum
handler = Mangum(app, lifespan="off")


def lambda_handler(event, context):
    """
    AWS Lambda handler function
    """
    return handler(event, context)
