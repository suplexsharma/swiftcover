# 📋 Quick Reference Card

## 🚀 Quick Commands

### Local Development
```bash
# Start development server
python dev_server.py

# Or manually
cd api && python main.py

# Test API
curl http://localhost:8000/
curl -X POST http://localhost:8000/submit -H "Content-Type: application/json" -d @test-data.json
```

### AWS Deployment
```bash
# Automated
python deploy.py

# Manual - Create buckets
aws s3 mb s3://your-website-bucket
aws s3 mb s3://your-data-bucket

# Upload website
aws s3 cp index.html s3://your-website-bucket/ --content-type text/html

# View submissions
aws s3 ls s3://your-data-bucket/claims/ --recursive

# View Lambda logs
aws logs tail /aws/lambda/SwiftCoverClaimsAPI --follow
```

### Update Lambda
```bash
# Rebuild package
cd lambda-package
zip -r ../lambda-deployment.zip .

# Update function
aws lambda update-function-code \
  --function-name SwiftCoverClaimsAPI \
  --zip-file fileb://lambda-deployment.zip
```

---

## 📂 Important Files

| File | Purpose |
|------|---------|
| `index.html` | Production form |
| `api/main.py` | Local API server |
| `api/main_s3.py` | AWS Lambda API |
| `lambda_function.py` | Lambda handler |
| `deploy.py` | Auto deployment |
| `test-data.json` | Sample test data |

---

## 🔗 Important URLs

After deployment, save these:

```
Website: http://BUCKET-NAME.s3-website-REGION.amazonaws.com
API: https://API-ID.execute-api.REGION.amazonaws.com
Docs: https://API-ID.execute-api.REGION.amazonaws.com/docs
```

---

## 🐛 Common Issues

### Form submission fails
1. Check API URL in index.html (line ~567)
2. Verify CORS configuration
3. Check Lambda logs

### Lambda timeout
1. Check CloudWatch logs
2. Increase timeout: `aws lambda update-function-configuration --function-name SwiftCoverClaimsAPI --timeout 60`

### CORS error
```javascript
// In api/main_s3.py, update:
allow_origins=["https://your-actual-domain.com"]
```

### Missing data
1. Check S3 bucket permissions
2. Verify Lambda execution role
3. Check BUCKET_NAME environment variable

---

## 💰 Costs (Approximate)

- S3 Website: $1-2/month
- Lambda: $0 (free tier)
- API Gateway: $1/month
- Data Storage: <$1/month
- **Total: ~$2-5/month**

---

## 🔒 Security Checklist

- [ ] Update CORS to specific domain
- [ ] Enable API Gateway throttling
- [ ] Add authentication to admin endpoints
- [ ] Enable S3 encryption
- [ ] Use HTTPS (CloudFront)
- [ ] Review IAM policies
- [ ] Enable CloudWatch alarms

---

## 📊 Monitoring

```bash
# Lambda metrics
aws cloudwatch get-metric-statistics \
  --namespace AWS/Lambda \
  --metric-name Invocations \
  --dimensions Name=FunctionName,Value=SwiftCoverClaimsAPI \
  --start-time 2026-02-01T00:00:00Z \
  --end-time 2026-02-16T00:00:00Z \
  --period 3600 \
  --statistics Sum

# API Gateway metrics
aws cloudwatch get-metric-statistics \
  --namespace AWS/ApiGateway \
  --metric-name Count \
  --dimensions Name=ApiId,Value=YOUR-API-ID \
  --start-time 2026-02-01T00:00:00Z \
  --end-time 2026-02-16T00:00:00Z \
  --period 3600 \
  --statistics Sum
```

---

## 🔧 Useful AWS CLI Commands

```bash
# List all S3 buckets
aws s3 ls

# Sync local folder to S3
aws s3 sync . s3://your-bucket/ --exclude "*.py" --exclude "env/*"

# Enable S3 versioning
aws s3api put-bucket-versioning \
  --bucket your-data-bucket \
  --versioning-configuration Status=Enabled

# Get Lambda function info
aws lambda get-function --function-name SwiftCoverClaimsAPI

# Update Lambda environment variable
aws lambda update-function-configuration \
  --function-name SwiftCoverClaimsAPI \
  --environment Variables={BUCKET_NAME=new-bucket-name}

# Delete Lambda function (careful!)
aws lambda delete-function --function-name SwiftCoverClaimsAPI

# Empty S3 bucket before deletion
aws s3 rm s3://your-bucket/ --recursive

# Delete S3 bucket
aws s3 rb s3://your-bucket/
```

---

## 📞 Support

### Resources
- Main docs: `README.md`
- Deployment guide: `README-DEPLOYMENT.md`
- Implementation summary: `IMPLEMENTATION-SUMMARY.md`
- Deployment checklist: `DEPLOYMENT-CHECKLIST.md`

### AWS Documentation
- Lambda: https://docs.aws.amazon.com/lambda/
- S3: https://docs.aws.amazon.com/s3/
- API Gateway: https://docs.aws.amazon.com/apigateway/

### FastAPI
- Docs: https://fastapi.tiangolo.com/
- Tutorial: https://fastapi.tiangolo.com/tutorial/

---

## 🎯 Next Steps After Deployment

1. **Test thoroughly** - Submit multiple test claims
2. **Monitor for 24h** - Watch CloudWatch logs
3. **Update CORS** - Restrict to your domain
4. **Add CloudFront** - Enable HTTPS
5. **Set up alarms** - Get notified of issues
6. **Create backups** - Enable S3 versioning
7. **Document** - Save all URLs and configs

---

**Last Updated:** 2026-02-16
