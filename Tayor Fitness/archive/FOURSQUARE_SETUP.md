# Foursquare API Setup Guide

## Why Foursquare?
- **100% FREE** for up to 100,000 API calls per month
- ~90% accuracy compared to Google Places
- Excellent gym and fitness facility coverage
- Simple API with good documentation

## Step-by-Step Setup (5 minutes)

### 1. Create a Foursquare Account
1. Go to: https://foursquare.com/developers/signup
2. Sign up with email (or use Google/Apple login)
3. Verify your email address

### 2. Create a Project
1. Log in to: https://foursquare.com/developers/home
2. Click "Create a new project"
3. Project name: `Texas Gym Analysis`
4. Click "Create"

### 3. Get Your API Key
1. In your project dashboard, find the **API Keys** section
2. Copy your **API Key** (looks like: `fsq3abcdefghijklmnopqrstuvwxyz1234567890`)
3. Keep this private!

### 4. Add to Configuration
1. Open `config.json` in the Tayor Fitness folder
2. Add your key:
```json
{
  "FOURSQUARE_API_KEY": "fsq3YOUR_KEY_HERE",
  ...
}
```
3. Save the file

### 5. Test It
Run the analysis:
```bash
python gym_analysis.py
```

You should see messages like:
```
OSM data insufficient (9 < 10), trying Foursquare...
Querying Foursquare API for gyms...
Foursquare returned 15 gyms
Combined total: 24 raw gyms (OSM + Foursquare)
```

## Configuration Options

### Adjust Foursquare Threshold
In `config.json`, change when Foursquare kicks in:

```json
{
  "foursquare_min_osm_gyms": 10,  // Use Foursquare if OSM finds < 10 gyms
  "use_foursquare_fallback": true  // Enable/disable Foursquare
}
```

### Disable Foursquare
Set to `false` if you only want OSM data:
```json
{
  "use_foursquare_fallback": false
}
```

## API Limits
- **Free Tier**: 100,000 calls/month
- **Current usage**: ~10 calls per analysis run (1 per city that needs it)
- **You can run**: 10,000 analyses per month before hitting limits

## Troubleshooting

### "Foursquare API key not configured"
- Make sure you added the key to `config.json`
- Check for typos
- Key should start with `fsq3`

### "Foursquare API error: 401"
- Invalid API key
- Copy the key again from Foursquare dashboard

### "Foursquare API error: 429"
- Rate limit exceeded (unlikely with 100k/month)
- Wait a few minutes and try again

## Cost Comparison
- **Foursquare**: FREE (100k calls/month)
- **Google Places**: $17 per 1,000 calls
- **For 10 cities**: Foursquare = $0, Google = $8-10

## Support
Foursquare documentation: https://docs.foursquare.com/

