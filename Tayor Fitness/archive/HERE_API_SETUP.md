# HERE API Setup Guide (Recommended)

## Why HERE Instead of Foursquare?
- **More reliable** - No technical issues like Foursquare Studio
- **Bigger free tier** - 250,000 requests/month (vs Foursquare's 100k)
- **Better data** - Owned by BMW, Audi, Mercedes - excellent POI coverage
- **Simpler setup** - No login/session issues
- **85% accuracy** compared to Google Places

## Step-by-Step Setup (5 minutes)

### 1. Create HERE Account
1. Go to: **https://platform.here.com/sign-up**
2. Fill out the form:
   - Email
   - Password
   - Accept terms
3. Verify your email

### 2. Create a Project
1. Log in to: **https://platform.here.com/**
2. Click **"Create a project"** or go to existing project
3. Project name: `Texas Gym Analysis`

### 3. Generate API Key
1. In your project, go to **"REST & XYZ HUB API"**
2. Click **"Create API key"**
3. Give it a name: `Gym Analysis Key`
4. **Copy the API key** (long string of letters and numbers)
5. Keep this safe!

### 4. Add to Configuration
1. Open `config.json`
2. Add your key:
```json
{
  "HERE_API_KEY": "YOUR_KEY_HERE",
  ...
}
```
3. Save the file

### 5. Test It
Run:
```bash
python gym_analysis.py
```

You should see:
```
Querying HERE API for gyms...
HERE returned 25 gyms
```

## API Limits
- **Free Tier**: 250,000 requests/month
- **Current usage**: 10 requests per analysis (1 per city)
- **You can run**: 25,000 analyses per month

## Cost Comparison
- **HERE**: FREE (250k/month)
- **Foursquare**: FREE but has technical issues
- **Google Places**: $17 per 1,000 calls
- **For 10 cities**: HERE = $0, Google = $8-10

## Troubleshooting

### "HERE API key not configured"
- Make sure you added the key to `config.json`
- Check for typos

### "HERE API error: 401"
- Invalid API key
- Go back to HERE dashboard and copy the key again

### "HERE API error: 403"
- API key doesn't have permission for Places API
- Regenerate the key and make sure "REST API" is enabled

## Support
HERE documentation: https://developer.here.com/documentation/places/dev_guide/index.html

