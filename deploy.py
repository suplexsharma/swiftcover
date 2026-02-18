#!/usr/bin/env python3
"""
Deployment helper script for Swift Cover Claims application
This script automates the deployment process to AWS
"""

import subprocess
import sys
import json
import os
from pathlib import Path

def run_command(command, description):
    """Run a shell command and handle errors"""
    print(f"\n{'='*60}")
    print(f"  {description}")
    print(f"{'='*60}")
    print(f"Command: {command}\n")
    
    result = subprocess.run(command, shell=True, capture_output=True, text=True)
    
    if result.returncode != 0:
        print(f"❌ Error: {result.stderr}")
        return None
    
    print(f"✅ Success")
    if result.stdout:
        print(result.stdout)
    return result.stdout


def main():
    print("""
    ╔══════════════════════════════════════════════════════════╗
    ║   Swift Cover Claims - AWS Deployment Helper            ║
    ╚══════════════════════════════════════════════════════════╝
    """)
    
    # Get configuration
    print("\n📋 Configuration Setup\n")
    
    website_bucket = input("Enter S3 bucket name for website (e.g., swiftcover-claims): ").strip()
    data_bucket = input("Enter S3 bucket name for data storage (e.g., swiftcover-claims-data): ").strip()
    region = input("Enter AWS region (e.g., us-east-1): ").strip()
    
    print(f"\n🎯 Using configuration:")
    print(f"   Website Bucket: {website_bucket}")
    print(f"   Data Bucket: {data_bucket}")
    print(f"   Region: {region}")
    
    confirm = input("\nProceed with deployment? (yes/no): ").strip().lower()
    if confirm != 'yes':
        print("❌ Deployment cancelled")
        return
    
    # Step 1: Create S3 buckets
    run_command(
        f"aws s3 mb s3://{website_bucket} --region {region}",
        "Creating website bucket"
    )
    
    run_command(
        f"aws s3 mb s3://{data_bucket} --region {region}",
        "Creating data bucket"
    )
    
    # Step 2: Enable website hosting
    run_command(
        f"aws s3 website s3://{website_bucket} --index-document index.html",
        "Enabling static website hosting"
    )
    
    # Step 3: Set bucket policy
    policy = {
        "Version": "2012-10-17",
        "Statement": [{
            "Sid": "PublicReadGetObject",
            "Effect": "Allow",
            "Principal": "*",
            "Action": "s3:GetObject",
            "Resource": f"arn:aws:s3:::{website_bucket}/*"
        }]
    }
    
    with open("temp-bucket-policy.json", "w") as f:
        json.dump(policy, f)
    
    run_command(
        f"aws s3api put-bucket-policy --bucket {website_bucket} --policy file://temp-bucket-policy.json",
        "Setting bucket policy"
    )
    
    os.remove("temp-bucket-policy.json")
    
    # Step 4: Upload website files
    run_command(
        f"aws s3 cp index.html s3://{website_bucket}/ --content-type text/html",
        "Uploading index.html"
    )
    
    # Step 5: Create Lambda package
    print("\n📦 Creating Lambda deployment package...")
    
    if Path("lambda-package").exists():
        subprocess.run("rmdir /s /q lambda-package", shell=True)
    
    os.makedirs("lambda-package", exist_ok=True)
    
    run_command(
        "pip install -r requirements.txt -t lambda-package --upgrade",
        "Installing dependencies"
    )
    
    run_command(
        "pip install -r requirements-lambda.txt -t lambda-package --upgrade",
        "Installing Lambda dependencies"
    )
    
    # Copy files
    subprocess.run("xcopy /E /I api lambda-package\\api", shell=True)
    subprocess.run("copy lambda_function.py lambda-package\\", shell=True)
    
    # Create ZIP
    os.chdir("lambda-package")
    run_command(
        f"powershell Compress-Archive -Path * -DestinationPath ../lambda-deployment.zip -Force",
        "Creating deployment ZIP"
    )
    os.chdir("..")
    
    # Step 6: Create IAM role
    trust_policy = {
        "Version": "2012-10-17",
        "Statement": [{
            "Effect": "Allow",
            "Principal": {"Service": "lambda.amazonaws.com"},
            "Action": "sts:AssumeRole"
        }]
    }
    
    with open("temp-trust-policy.json", "w") as f:
        json.dump(trust_policy, f)
    
    run_command(
        "aws iam create-role --role-name SwiftCoverLambdaRole --assume-role-policy-document file://temp-trust-policy.json",
        "Creating IAM role"
    )
    
    os.remove("temp-trust-policy.json")
    
    run_command(
        "aws iam attach-role-policy --role-name SwiftCoverLambdaRole --policy-arn arn:aws:iam::aws:policy/service-role/AWSLambdaBasicExecutionRole",
        "Attaching Lambda execution policy"
    )
    
    run_command(
        "aws iam attach-role-policy --role-name SwiftCoverLambdaRole --policy-arn arn:aws:iam::aws:policy/AmazonS3FullAccess",
        "Attaching S3 access policy"
    )
    
    # Step 7: Create Lambda function
    role_arn_output = run_command(
        "aws iam get-role --role-name SwiftCoverLambdaRole --query Role.Arn --output text",
        "Getting role ARN"
    )
    
    if role_arn_output:
        role_arn = role_arn_output.strip()
        
        print("\n⏳ Waiting for role to be ready...")
        subprocess.run("timeout /t 10", shell=True)
        
        run_command(
            f"aws lambda create-function --function-name SwiftCoverClaimsAPI --runtime python3.11 --role {role_arn} --handler lambda_function.lambda_handler --zip-file fileb://lambda-deployment.zip --timeout 30 --memory-size 512 --environment Variables={{BUCKET_NAME={data_bucket}}} --region {region}",
            "Creating Lambda function"
        )
    
    # Step 8: Create API Gateway
    api_output = run_command(
        f"aws apigatewayv2 create-api --name SwiftCoverClaimsAPI --protocol-type HTTP --region {region}",
        "Creating API Gateway"
    )
    
    if api_output:
        api_data = json.loads(api_output)
        api_id = api_data['ApiId']
        api_endpoint = api_data['ApiEndpoint']
        
        print(f"\n✅ API Gateway created!")
        print(f"   API ID: {api_id}")
        print(f"   API Endpoint: {api_endpoint}")
        
        # Save configuration
        config = {
            "website_bucket": website_bucket,
            "data_bucket": data_bucket,
            "region": region,
            "api_id": api_id,
            "api_endpoint": api_endpoint
        }
        
        with open("deployment-config.json", "w") as f:
            json.dump(config, f, indent=2)
        
        print(f"\n🎉 Deployment Complete!")
        print(f"\n📝 Next Steps:")
        print(f"   1. Update index.html with API endpoint: {api_endpoint}")
        print(f"   2. Re-upload index.html to S3")
        print(f"   3. Access website at: http://{website_bucket}.s3-website-{region}.amazonaws.com")
        print(f"\n💾 Configuration saved to deployment-config.json")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n❌ Deployment cancelled by user")
        sys.exit(1)
    except Exception as e:
        print(f"\n\n❌ Error: {e}")
        sys.exit(1)
