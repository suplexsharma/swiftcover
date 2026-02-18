# 🚀 Deployment Checklist

Use this checklist to ensure a smooth deployment to AWS S3.

## Phase 1: Pre-Deployment ✅

### Local Setup
- [ ] Python 3.11+ installed
- [ ] AWS CLI installed (`aws --version`)
- [ ] AWS credentials configured (`aws configure`)
- [ ] Dependencies installed (`pip install -r requirements.txt`)
- [ ] Virtual environment activated (optional but recommended)

### Testing Locally
- [ ] Run `python dev_server.py` or `python api/main.py`
- [ ] API responds at `http://localhost:8000`
- [ ] API docs accessible at `http://localhost:8000/docs`
- [ ] Form opens in browser
- [ ] Form submission works locally
- [ ] Data saved correctly (check `data/` folder)

### Code Review
- [ ] All form fields present and labeled correctly
- [ ] German text is correct
- [ ] Logos display properly
- [ ] Form validation works
- [ ] Error messages display
- [ ] Success message displays after submission

---

## Phase 2: AWS Preparation ☁️

### AWS Account
- [ ] AWS account active
- [ ] Payment method configured
- [ ] IAM user with appropriate permissions:
  - [ ] S3 full access
  - [ ] Lambda full access
  - [ ] API Gateway full access
  - [ ] IAM role creation
  - [ ] CloudWatch logs access

### AWS CLI Configuration
- [ ] `aws sts get-caller-identity` works
- [ ] Correct region selected
- [ ] Credentials have necessary permissions

### Choose Names
- [ ] Website bucket name: `________________`
- [ ] Data bucket name: `________________`
- [ ] AWS region: `________________`
- [ ] Lambda function name: `SwiftCoverClaimsAPI`

---

## Phase 3: Deployment 🚀

### Option A: Automated Deployment

- [ ] Run `python deploy.py`
- [ ] Follow prompts
- [ ] Enter bucket names and region
- [ ] Wait for completion
- [ ] Note the API Gateway URL
- [ ] Save `deployment-config.json` file

### Option B: Manual Deployment

#### Step 1: Create S3 Buckets
- [ ] Create website bucket
  ```bash
  aws s3 mb s3://your-website-bucket
  ```
- [ ] Create data bucket
  ```bash
  aws s3 mb s3://your-data-bucket
  ```

#### Step 2: Configure Website Bucket
- [ ] Enable static website hosting
  ```bash
  aws s3 website s3://your-website-bucket --index-document index.html
  ```
- [ ] Create bucket policy file
- [ ] Apply bucket policy
- [ ] Disable block public access

#### Step 3: Upload Website
- [ ] Upload index.html
  ```bash
  aws s3 cp index.html s3://your-website-bucket/ --content-type text/html
  ```

#### Step 4: Create Lambda Package
- [ ] Create `lambda-package` directory
- [ ] Install dependencies
  ```bash
  pip install -r requirements.txt -t lambda-package
  pip install -r requirements-lambda.txt -t lambda-package
  ```
- [ ] Copy API code to package
- [ ] Copy lambda_function.py
- [ ] Create ZIP file
  ```bash
  cd lambda-package
  zip -r ../lambda-deployment.zip .
  ```

#### Step 5: Create IAM Role
- [ ] Create trust policy JSON
- [ ] Create role
  ```bash
  aws iam create-role --role-name SwiftCoverLambdaRole --assume-role-policy-document file://trust-policy.json
  ```
- [ ] Attach Lambda execution policy
- [ ] Attach S3 access policy
- [ ] Note the Role ARN

#### Step 6: Create Lambda Function
- [ ] Wait 10 seconds after role creation
- [ ] Create Lambda function
  ```bash
  aws lambda create-function \
    --function-name SwiftCoverClaimsAPI \
    --runtime python3.11 \
    --role YOUR_ROLE_ARN \
    --handler lambda_function.lambda_handler \
    --zip-file fileb://lambda-deployment.zip \
    --timeout 30 \
    --memory-size 512 \
    --environment Variables={BUCKET_NAME=your-data-bucket}
  ```

#### Step 7: Create API Gateway
- [ ] Create HTTP API
  ```bash
  aws apigatewayv2 create-api \
    --name SwiftCoverClaimsAPI \
    --protocol-type HTTP
  ```
- [ ] Note the API ID
- [ ] Configure CORS
- [ ] Create integration
- [ ] Create routes (POST /submit, GET /)
- [ ] Create stage
- [ ] Note the API endpoint URL

#### Step 8: Grant Permissions
- [ ] Add Lambda permission for API Gateway
  ```bash
  aws lambda add-permission \
    --function-name SwiftCoverClaimsAPI \
    --statement-id apigateway-invoke \
    --action lambda:InvokeFunction \
    --principal apigateway.amazonaws.com
  ```

---

## Phase 4: Configuration 🔧

### Update Frontend
- [ ] Open `index.html`
- [ ] Find line ~567: `fetch("https://YOUR_API_GATEWAY_URL/submit"`
- [ ] Replace with actual API Gateway URL
- [ ] Save file

### Re-upload
- [ ] Upload updated index.html
  ```bash
  aws s3 cp index.html s3://your-website-bucket/ --content-type text/html
  ```

### Record URLs
- [ ] Website URL: `http://your-website-bucket.s3-website-REGION.amazonaws.com`
- [ ] API URL: `https://API-ID.execute-api.REGION.amazonaws.com`
- [ ] Save these URLs in a safe place

---

## Phase 5: Testing 🧪

### API Testing
- [ ] Test health endpoint
  ```bash
  curl https://YOUR-API-URL/
  ```
- [ ] Test submission endpoint
  ```bash
  curl -X POST https://YOUR-API-URL/submit \
    -H "Content-Type: application/json" \
    -d @test-data.json
  ```
- [ ] Check response is successful

### Frontend Testing
- [ ] Open website URL in browser
- [ ] Form loads correctly
- [ ] All fields are present
- [ ] Fill out form with test data
- [ ] Submit form
- [ ] Success message displays
- [ ] No console errors

### Data Verification
- [ ] Check S3 data bucket
  ```bash
  aws s3 ls s3://your-data-bucket/claims/ --recursive
  ```
- [ ] Verify submission files exist
- [ ] Download and verify JSON structure
  ```bash
  aws s3 cp s3://your-data-bucket/claims/2026/02/UUID.json -
  ```

### Cross-Browser Testing
- [ ] Test in Chrome
- [ ] Test in Firefox
- [ ] Test in Safari
- [ ] Test in Edge
- [ ] Test on mobile device

### Form Validation Testing
- [ ] Try submitting empty form (should fail)
- [ ] Try invalid email (should fail)
- [ ] Try without accepting declaration (should fail)
- [ ] Try with all valid data (should succeed)

---

## Phase 6: Monitoring & Logging 📊

### CloudWatch Setup
- [ ] Enable Lambda logging
- [ ] Check logs after submission
  ```bash
  aws logs tail /aws/lambda/SwiftCoverClaimsAPI --follow
  ```
- [ ] Verify no errors in logs

### S3 Logging (Optional)
- [ ] Enable S3 access logging
- [ ] Create logging bucket
- [ ] Configure logging

### Alarms (Optional)
- [ ] Create CloudWatch alarm for Lambda errors
- [ ] Create alarm for high latency
- [ ] Set up SNS notifications

---

## Phase 7: Production Hardening 🔒

### Security
- [ ] Update CORS to specific domain (not *)
  ```javascript
  allow_origins=["https://your-domain.com"]
  ```
- [ ] Enable API Gateway throttling
- [ ] Set up API keys or authentication (for admin endpoints)
- [ ] Enable AWS WAF (optional, for DDoS protection)
- [ ] Review and restrict IAM policies

### Performance
- [ ] Configure Lambda reserved concurrency if needed
- [ ] Enable X-Ray tracing (optional)
- [ ] Set up CloudFront for CDN (optional)

### Backup
- [ ] Enable S3 versioning on data bucket
  ```bash
  aws s3api put-bucket-versioning \
    --bucket your-data-bucket \
    --versioning-configuration Status=Enabled
  ```
- [ ] Set up S3 lifecycle policies
- [ ] Configure cross-region replication (optional)

---

## Phase 8: Optional Enhancements ✨

### CloudFront (HTTPS)
- [ ] Create CloudFront distribution
- [ ] Point to S3 website
- [ ] Request SSL certificate in ACM
- [ ] Configure custom domain
- [ ] Update DNS records

### Custom Domain
- [ ] Register domain (or use existing)
- [ ] Create hosted zone in Route 53
- [ ] Update nameservers
- [ ] Create CNAME/Alias records
- [ ] Test custom domain

### Email Notifications
- [ ] Create SNS topic
- [ ] Subscribe email address
- [ ] Update Lambda to send SNS notification
- [ ] Test notification

### Admin Dashboard
- [ ] Create admin interface
- [ ] Add authentication
- [ ] Display submissions list
- [ ] Export functionality

---

## Phase 9: Documentation 📝

### Internal Documentation
- [ ] Document API endpoint URLs
- [ ] Document AWS resource names
- [ ] Document IAM roles and policies
- [ ] Create runbook for common tasks
- [ ] Document backup/restore procedures

### User Guide (Optional)
- [ ] Create user guide for form
- [ ] Add help text
- [ ] Create FAQ section
- [ ] Add contact information

---

## Phase 10: Handoff & Maintenance 🤝

### Knowledge Transfer
- [ ] Share deployment-config.json
- [ ] Share AWS credentials (securely)
- [ ] Explain architecture
- [ ] Walk through CloudWatch logs
- [ ] Demonstrate form submission flow

### Ongoing Maintenance
- [ ] Schedule monthly cost review
- [ ] Set up log rotation
- [ ] Plan for data retention/archival
- [ ] Schedule security reviews
- [ ] Plan for Lambda/dependency updates

### Support Plan
- [ ] Document who to contact for issues
- [ ] Create escalation process
- [ ] Set up monitoring alerts
- [ ] Plan for peak traffic

---

## 📊 Post-Deployment Checklist

### First Week
- [ ] Monitor submissions daily
- [ ] Check CloudWatch logs for errors
- [ ] Review costs in AWS billing
- [ ] Gather user feedback
- [ ] Fix any issues found

### First Month
- [ ] Review all submissions
- [ ] Analyze costs vs estimate
- [ ] Check Lambda cold start times
- [ ] Review error rates
- [ ] Plan optimizations if needed

### Ongoing
- [ ] Monthly cost review
- [ ] Quarterly security audit
- [ ] Update dependencies
- [ ] Review and archive old submissions
- [ ] Optimize based on usage patterns

---

## 🆘 Troubleshooting Guide

### Form doesn't load
- [ ] Check S3 bucket policy
- [ ] Verify static website hosting enabled
- [ ] Check bucket name in URL

### Form submission fails
- [ ] Check browser console for errors
- [ ] Verify API URL in index.html is correct
- [ ] Check CORS configuration
- [ ] Review Lambda logs in CloudWatch
- [ ] Test API endpoint directly with curl

### API returns 500 error
- [ ] Check CloudWatch logs
- [ ] Verify Lambda has S3 permissions
- [ ] Check environment variables
- [ ] Verify data bucket exists
- [ ] Test locally with same data

### Data not saved
- [ ] Check Lambda execution role
- [ ] Verify S3 bucket permissions
- [ ] Check CloudWatch logs for errors
- [ ] Verify bucket name in environment variable

### High costs
- [ ] Check CloudWatch logs for excessive calls
- [ ] Review Lambda execution time
- [ ] Check for API Gateway throttling
- [ ] Review S3 request patterns

---

## ✅ Final Verification

Before marking complete:
- [ ] Website accessible publicly
- [ ] API responds correctly
- [ ] Form submission works end-to-end
- [ ] Data saved in S3
- [ ] No errors in CloudWatch
- [ ] Documentation complete
- [ ] Credentials secured
- [ ] Monitoring active
- [ ] Costs within budget
- [ ] Stakeholders notified

---

## 📞 Need Help?

If you encounter issues:

1. Check the detailed guides:
   - README.md
   - README-DEPLOYMENT.md
   - IMPLEMENTATION-SUMMARY.md

2. Review AWS CloudWatch logs
3. Test API endpoint directly
4. Verify all configurations

5. Common commands:
   ```bash
   # View Lambda logs
   aws logs tail /aws/lambda/SwiftCoverClaimsAPI --follow
   
   # Test API
   curl https://YOUR-API-URL/health
   
   # List submissions
   aws s3 ls s3://your-data-bucket/claims/ --recursive
   
   # Download submission
   aws s3 cp s3://your-data-bucket/claims/PATH/file.json -
   ```

---

**Deployment Date:** _________________

**Deployed By:** _________________

**Website URL:** _________________

**API URL:** _________________

**Notes:** _________________

---

🎉 **Congratulations on your deployment!**
