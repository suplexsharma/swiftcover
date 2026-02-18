# Swift Cover Claims Form

A comprehensive insurance claims form application with FastAPI backend and S3 deployment.

## 🚀 Quick Start

### Prerequisites
- Python 3.11+
- AWS Account
- AWS CLI configured

### Local Development

1. **Install Dependencies**
```bash
pip install -r requirements.txt
```

2. **Run FastAPI Server Locally**
```bash
cd api
python main.py
```

The API will be available at `http://localhost:8000`

3. **Test Locally**
   - Open `index.html` in a browser
   - Update the API URL to `http://localhost:8000`
   - Test form submission

### Deploy to AWS

#### Option 1: Automated Deployment
```bash
python deploy.py
```

Follow the prompts to deploy to AWS automatically.

#### Option 2: Manual Deployment

See [README-DEPLOYMENT.md](README-DEPLOYMENT.md) for detailed step-by-step instructions.

## 📁 Project Structure

```
Swiftcover/
├── index.html                  # Frontend form (German language)
├── claims.html                 # Reference (original downloaded version)
├── api/
│   ├── main.py                # FastAPI app (local file storage)
│   └── main_s3.py             # FastAPI app (S3 storage for AWS)
├── lambda_function.py          # AWS Lambda handler
├── requirements.txt            # Python dependencies
├── requirements-lambda.txt     # Lambda-specific dependencies
├── deploy.py                   # Automated deployment script
├── README.md                   # This file
└── README-DEPLOYMENT.md        # Detailed deployment guide
```

## 📋 Form Fields

The form includes the following sections:

### Angaben (Details)
- Land (Country)
- Unterkunftsagentur (Accommodation Agency)

### Persönliche Daten (Personal Data)
- Vorname (First Name)
- Nachname (Last Name)
- Geburtsdatum (Date of Birth)
- Email
- Telefon (Phone)
- Adresse (Address)

### Buchungsdetails (Booking Details)
- Einmalige Deckungs-ID (Unique Coverage ID)
- Reiseziel Land (Destination Country)
- Reiseziel Stadt (Destination City)
- Buchungsdatum (Booking Date)
- Ankunftsdatum (Arrival Date)
- Abreisedatum (Departure Date)

### Bankverbindung (Bank Details)
- Kontoinhaber (Account Holder)
- Name der Bank (Bank Name)
- Land der Bank (Bank Country)
- Kontonummer (Account Number)
- Bankleitzahl (Bank Code)
- IBAN
- SWIFT-Code

### Schadensdetails (Claim Details)
- Vorfallsdatum (Incident Date)
- Forderungsbetrag (Claim Amount)
- Beschreibung (Description)
- Declaration checkbox

## 🔧 API Endpoints

### POST /submit
Submit a new claim

**Request Body:**
```json
{
  "land": "Germany",
  "vorname": "Max",
  "nachname": "Mustermann",
  "geburtsdatum": "01/01/1990",
  "email": "max@example.com",
  "telefon": "+49123456789",
  "adresse": "Test Street 123, 12345 Berlin",
  "deckungs_id": "SC-123456",
  "reiseziel_land": "Spain",
  "reiseziel_stadt": "Barcelona",
  "buchungsdatum": "15/01/2026",
  "ankunftsdatum": "15/02/2026",
  "abreisedatum": "22/02/2026",
  "kontoinhaber": "Max Mustermann",
  "bank_name": "Deutsche Bank",
  "bank_land": "Germany",
  "iban": "DE89370400440532013000",
  "vorfallsdatum": "18/02/2026",
  "forderungsbetrag": "500.00",
  "beschreibung": "Medical emergency during trip",
  "erklaerung": "on"
}
```

**Response:**
```json
{
  "success": true,
  "message": "Claim submitted successfully",
  "submission_id": "uuid-here",
  "timestamp": "2026-02-16T10:30:00"
}
```

### GET /
Health check endpoint

### GET /submissions
List all submissions (admin)

### GET /submissions/{id}
Get specific submission by ID

## 🔒 Security Considerations

### For Production:
1. **Add Authentication**: Implement API key or JWT authentication for admin endpoints
2. **Restrict CORS**: Update CORS origins to your specific domain
3. **Rate Limiting**: Configure API Gateway throttling
4. **Data Encryption**: Enable S3 encryption (already configured)
5. **HTTPS**: Use CloudFront with SSL certificate
6. **Input Validation**: Already implemented with Pydantic
7. **Logging**: Enable CloudWatch logging

## 💰 Cost Estimation

For approximately 1000 submissions/month:
- S3 Hosting: ~$1
- Lambda: ~$0 (within free tier)
- API Gateway: ~$1
- Data Storage: <$1
- **Total: ~$2-5/month**

## 🧪 Testing

### Test API Locally
```bash
# Start the server
python api/main.py

# Test submission
curl -X POST http://localhost:8000/submit \
  -H "Content-Type: application/json" \
  -d @test-data.json
```

### Test Form Locally
1. Update API URL in index.html to localhost
2. Open index.html in browser
3. Fill and submit form
4. Check data/ folder for submission

## 📊 Monitoring

### View Logs (AWS)
```bash
aws logs tail /aws/lambda/SwiftCoverClaimsAPI --follow
```

### View Submissions (AWS)
```bash
aws s3 ls s3://swiftcover-claims-data/claims/
```

### Download Submission
```bash
aws s3 cp s3://swiftcover-claims-data/claims/2026/02/submission-id.json -
```

## 🛠️ Maintenance

### Update Lambda Function
```bash
# Make code changes
# Recreate deployment package
zip -r lambda-deployment.zip .

# Update function
aws lambda update-function-code \
  --function-name SwiftCoverClaimsAPI \
  --zip-file fileb://lambda-deployment.zip
```

### Update Website
```bash
aws s3 cp index.html s3://your-bucket-name/ --content-type text/html
```

## 🐛 Troubleshooting

### Form submission fails
- Check browser console for errors
- Verify API URL is correct
- Check CORS configuration
- Review Lambda logs in CloudWatch

### Lambda timeout
- Increase timeout in Lambda configuration (currently 30s)
- Optimize S3 operations

### Missing data
- Verify S3 bucket permissions
- Check Lambda execution role
- Review CloudWatch logs

## 📚 Additional Resources

- [FastAPI Documentation](https://fastapi.tiangolo.com/)
- [AWS Lambda Documentation](https://docs.aws.amazon.com/lambda/)
- [AWS S3 Static Website Hosting](https://docs.aws.amazon.com/AmazonS3/latest/userguide/WebsiteHosting.html)
- [Pydantic Documentation](https://docs.pydantic.dev/)

## 📞 Support

For issues or questions:
1. Check the deployment guide: `README-DEPLOYMENT.md`
2. Review AWS CloudWatch logs
3. Verify configuration in `deployment-config.json`

## ⚖️ License

Proprietary - Swift Cover & Traum Ferienwohnungen

---

**Note**: This is a production-ready application. Ensure you follow security best practices and comply with data protection regulations (GDPR, etc.) when handling personal information.
