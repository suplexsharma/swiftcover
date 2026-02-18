# Swift Cover Claims Form - Deployment Guide

## Overview
This guide will walk you through deploying the Swift Cover claims form to AWS S3 (static website) and setting up the FastAPI backend on AWS Lambda with API Gateway.

## Architecture
- **Frontend**: Static HTML hosted on S3 bucket (website hosting enabled)
- **Backend**: FastAPI application running on AWS Lambda
- **API Gateway**: HTTP API to expose Lambda function
- **Data Storage**: JSON files stored in S3 bucket

## Prerequisites
- AWS Account with appropriate permissions
- AWS CLI installed and configured
- Python 3.11+ installed locally
- Basic knowledge of AWS services

---

## Part 1: Deploy Frontend to S3

### Step 1: Create S3 Bucket for Website
```bash
# Replace 'your-bucket-name' with your desired bucket name
aws s3 mb s3://your-bucket-name

# Enable static website hosting
aws s3 website s3://your-bucket-name --index-document index.html
```

### Step 2: Configure Bucket Policy for Public Access
Create a file `bucket-policy.json`:
```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Sid": "PublicReadGetObject",
      "Effect": "Allow",
      "Principal": "*",
      "Action": "s3:GetObject",
      "Resource": "arn:aws:s3:::your-bucket-name/*"
    }
  ]
}
```

Apply the policy:
```bash
aws s3api put-bucket-policy --bucket your-bucket-name --policy file://bucket-policy.json
```

### Step 3: Disable Block Public Access
```bash
aws s3api put-public-access-block --bucket your-bucket-name \
  --public-access-block-configuration \
  BlockPublicAcls=false,IgnorePublicAcls=false,BlockPublicPolicy=false,RestrictPublicBuckets=false
```

### Step 4: Upload Website Files
```bash
# Upload index.html
aws s3 cp index.html s3://your-bucket-name/ --content-type "text/html"

# Upload claims.html (for reference)
aws s3 cp claims.html s3://your-bucket-name/ --content-type "text/html"
```

### Step 5: Get Website URL
Your website will be accessible at:
```
http://your-bucket-name.s3-website-YOUR-REGION.amazonaws.com
```

Or with HTTPS via CloudFront (optional but recommended):
```
https://YOUR-DISTRIBUTION-ID.cloudfront.net
```

---

## Part 2: Deploy Backend API to AWS Lambda

### Step 1: Create S3 Bucket for Data Storage
```bash
# Create bucket for storing claim submissions
aws s3 mb s3://swiftcover-claims-data
```

### Step 2: Prepare Lambda Deployment Package

Navigate to your project directory and create a deployment package:

```bash
# Create a deployment directory
mkdir lambda-package
cd lambda-package

# Install dependencies
pip install -r ../requirements.txt -t .
pip install -r ../requirements-lambda.txt -t .

# Copy your application code
cp -r ../api .
cp ../lambda_function.py .

# Create ZIP file
zip -r ../lambda-deployment.zip .
cd ..
```

### Step 3: Create IAM Role for Lambda

Create a file `lambda-trust-policy.json`:
```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Effect": "Allow",
      "Principal": {
        "Service": "lambda.amazonaws.com"
      },
      "Action": "sts:AssumeRole"
    }
  ]
}
```

Create the role:
```bash
aws iam create-role \
  --role-name SwiftCoverLambdaRole \
  --assume-role-policy-document file://lambda-trust-policy.json
```

Attach policies:
```bash
# Basic Lambda execution
aws iam attach-role-policy \
  --role-name SwiftCoverLambdaRole \
  --policy-arn arn:aws:iam::aws:policy/service-role/AWSLambdaBasicExecutionRole

# S3 access for data storage
aws iam attach-role-policy \
  --role-name SwiftCoverLambdaRole \
  --policy-arn arn:aws:iam::aws:policy/AmazonS3FullAccess
```

### Step 4: Create Lambda Function

```bash
# Get the role ARN
ROLE_ARN=$(aws iam get-role --role-name SwiftCoverLambdaRole --query 'Role.Arn' --output text)

# Create Lambda function
aws lambda create-function \
  --function-name SwiftCoverClaimsAPI \
  --runtime python3.11 \
  --role $ROLE_ARN \
  --handler lambda_function.lambda_handler \
  --zip-file fileb://lambda-deployment.zip \
  --timeout 30 \
  --memory-size 512 \
  --environment Variables={BUCKET_NAME=swiftcover-claims-data}
```

### Step 5: Update Lambda Function (for future updates)
```bash
aws lambda update-function-code \
  --function-name SwiftCoverClaimsAPI \
  --zip-file fileb://lambda-deployment.zip
```

---

## Part 3: Create API Gateway

### Step 1: Create HTTP API
```bash
aws apigatewayv2 create-api \
  --name SwiftCoverClaimsAPI \
  --protocol-type HTTP \
  --target arn:aws:lambda:YOUR-REGION:YOUR-ACCOUNT-ID:function:SwiftCoverClaimsAPI
```

### Step 2: Configure CORS
```bash
# Get API ID from previous command output
API_ID="your-api-id"

aws apigatewayv2 update-api \
  --api-id $API_ID \
  --cors-configuration \
  AllowOrigins="*",AllowMethods="GET,POST,OPTIONS",AllowHeaders="Content-Type,Authorization",MaxAge=300
```

### Step 3: Grant API Gateway Permission to Invoke Lambda
```bash
LAMBDA_ARN=$(aws lambda get-function --function-name SwiftCoverClaimsAPI --query 'Configuration.FunctionArn' --output text)

aws lambda add-permission \
  --function-name SwiftCoverClaimsAPI \
  --statement-id apigateway-invoke \
  --action lambda:InvokeFunction \
  --principal apigateway.amazonaws.com \
  --source-arn "arn:aws:execute-api:YOUR-REGION:YOUR-ACCOUNT-ID:$API_ID/*/*"
```

### Step 4: Create Routes and Integration

```bash
# Create integration
INTEGRATION_ID=$(aws apigatewayv2 create-integration \
  --api-id $API_ID \
  --integration-type AWS_PROXY \
  --integration-uri $LAMBDA_ARN \
  --payload-format-version 2.0 \
  --query 'IntegrationId' \
  --output text)

# Create route for POST /submit
aws apigatewayv2 create-route \
  --api-id $API_ID \
  --route-key "POST /submit" \
  --target integrations/$INTEGRATION_ID

# Create route for GET / (health check)
aws apigatewayv2 create-route \
  --api-id $API_ID \
  --route-key "GET /" \
  --target integrations/$INTEGRATION_ID

# Create default stage
aws apigatewayv2 create-stage \
  --api-id $API_ID \
  --stage-name '$default' \
  --auto-deploy
```

### Step 5: Get Your API Gateway URL
```bash
aws apigatewayv2 get-api --api-id $API_ID --query 'ApiEndpoint' --output text
```

The output will be something like:
```
https://abc123xyz.execute-api.us-east-1.amazonaws.com
```

---

## Part 4: Connect Frontend to Backend

### Update index.html with API URL

Edit `index.html` and replace the API URL:

```javascript
// Find this line (around line 567):
const response = await fetch("https://YOUR_API_GATEWAY_URL/submit", {

// Replace with your actual API Gateway URL:
const response = await fetch("https://abc123xyz.execute-api.us-east-1.amazonaws.com/submit", {
```

### Re-upload to S3
```bash
aws s3 cp index.html s3://your-bucket-name/ --content-type "text/html"
```

---

## Part 5: Testing

### Test the API Directly
```bash
curl -X POST https://YOUR-API-URL/submit \
  -H "Content-Type: application/json" \
  -d '{
    "land": "Germany",
    "vorname": "Max",
    "nachname": "Mustermann",
    "geburtsdatum": "01/01/1990",
    "email": "max@example.com",
    "adresse": "Test Street 123",
    "deckungs_id": "TEST123",
    "reiseziel_land": "Spain",
    "reiseziel_stadt": "Barcelona",
    "buchungsdatum": "01/01/2026",
    "ankunftsdatum": "15/02/2026",
    "abreisedatum": "22/02/2026",
    "kontoinhaber": "Max Mustermann",
    "bank_name": "Test Bank",
    "bank_land": "Germany",
    "vorfallsdatum": "10/02/2026",
    "forderungsbetrag": "500.00",
    "beschreibung": "Test claim",
    "erklaerung": "on"
  }'
```

### Test the Frontend
1. Open your S3 website URL in a browser
2. Fill out the form
3. Submit and verify the success message appears

### Check Stored Data

For Lambda-based storage, you'll need to modify the code to save to S3:

Update `api/main.py` to use S3:

```python
import boto3
import os

s3_client = boto3.client('s3')
BUCKET_NAME = os.environ.get('BUCKET_NAME', 'swiftcover-claims-data')

def save_submission(submission_data):
    """Save submission to S3"""
    submission_entry = {
        "id": str(uuid.uuid4()),
        "timestamp": datetime.now().isoformat(),
        "data": submission_data
    }
    
    file_key = f"claims/{submission_entry['id']}.json"
    
    s3_client.put_object(
        Bucket=BUCKET_NAME,
        Key=file_key,
        Body=json.dumps(submission_entry, ensure_ascii=False, indent=2),
        ContentType='application/json'
    )
    
    return submission_entry
```

---

## Part 6: Optional Enhancements

### Add CloudFront for HTTPS
```bash
# Create CloudFront distribution for S3 website
aws cloudfront create-distribution \
  --origin-domain-name your-bucket-name.s3-website-YOUR-REGION.amazonaws.com \
  --default-root-object index.html
```

### Set up Custom Domain
1. Use Route 53 to register/manage domain
2. Create SSL certificate in ACM
3. Update CloudFront to use custom domain

### Enable Monitoring
```bash
# Enable CloudWatch Logs for Lambda
aws lambda update-function-configuration \
  --function-name SwiftCoverClaimsAPI \
  --tracing-config Mode=Active
```

### Set up Email Notifications (SNS)
```bash
# Create SNS topic
aws sns create-topic --name SwiftCoverClaimsNotifications

# Subscribe email
aws sns subscribe \
  --topic-arn arn:aws:sns:REGION:ACCOUNT:SwiftCoverClaimsNotifications \
  --protocol email \
  --notification-endpoint your-email@example.com
```

---

## Costs Estimation

### Monthly Costs (approximate)
- **S3 Website Hosting**: $0.50 - $5
- **Lambda**: Free tier covers 1M requests/month
- **API Gateway**: $1 per million requests (HTTP API)
- **Data Storage (S3)**: $0.023 per GB
- **CloudFront (optional)**: ~$0.085 per GB transfer

**Total estimated cost for low-moderate traffic**: $5-20/month

---

## Security Considerations

1. **Enable HTTPS**: Use CloudFront with SSL certificate
2. **Rate Limiting**: Configure API Gateway throttling
3. **Data Encryption**: Enable S3 encryption at rest
4. **Access Logging**: Enable S3 and API Gateway logging
5. **Input Validation**: Already implemented in FastAPI
6. **CORS**: Restrict to your domain in production

---

## Troubleshooting

### Form submission fails
- Check browser console for errors
- Verify API Gateway URL in index.html
- Check Lambda function logs in CloudWatch
- Verify CORS configuration

### Lambda timeout
- Increase timeout in Lambda configuration
- Check for cold starts

### Permission errors
- Verify IAM roles and policies
- Check S3 bucket permissions
- Verify Lambda execution role

---

## Maintenance

### View Submissions
Access submissions via AWS CLI:
```bash
aws s3 ls s3://swiftcover-claims-data/claims/
aws s3 cp s3://swiftcover-claims-data/claims/SUBMISSION-ID.json -
```

### Update Application
1. Make changes locally
2. Create new deployment package
3. Update Lambda function
4. Update frontend files in S3

---

## Support & Contact

For issues or questions, refer to:
- AWS Lambda Documentation
- FastAPI Documentation
- AWS S3 Static Website Hosting Guide

---

## File Structure
```
Swiftcover/
├── index.html                      # Frontend form
├── claims.html                     # Reference (original)
├── requirements.txt                # Python dependencies
├── requirements-lambda.txt         # Lambda-specific dependencies
├── lambda_function.py              # Lambda handler
├── api/
│   └── main.py                    # FastAPI application
├── aws/
│   └── cloudformation-template.json
└── README-DEPLOYMENT.md           # This file
```
