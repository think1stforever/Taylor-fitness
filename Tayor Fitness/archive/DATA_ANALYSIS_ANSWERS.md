# Data Analysis Answers

## Question 1: Filtering CrossFit and Personal Training Gyms

### What Data Do We Have From HERE API?

**Currently Stored Fields:**
- ✅ **Gym Name** - Full business name
- ✅ **Address** - Complete street address
- ✅ **Latitude/Longitude** - Exact coordinates
- ✅ **Source Tag** - Which search term found it
- ❌ **Description** - NOT stored (could be added)
- ❌ **Category** - NOT stored (HERE has categories but we don't save them)
- ❌ **Square Footage** - NOT available from HERE Places API

**Answer: We only have NAMES, not descriptions.** However, names are usually sufficient to filter:
- "CrossFit [Name]" - Easy to filter
- "Personal Training Studio" - Easy to filter  
- "[Name] PT" or "[Name] Personal Training" - Easy to filter

### Solution: Filter Existing Data ✓

**I've created `filter_gym_types.py`** which:
1. Reads your existing `texas_gym_analysis.xlsx` file
2. Filters OUT gyms with these name patterns:
   - crossfit, cross fit, cf, xfit
   - personal training, personal trainer, pt, private training
3. Creates new file `texas_gym_analysis_filtered.xlsx`
4. **NO API calls** - just processes existing data

**To use it:**
```bash
python filter_gym_types.py
```

### Enhancement Option: Store More Data

If you want better filtering, we can modify the code to:
- Store HERE API's `categories` field (they provide category codes)
- Store `description` field if available
- Store `structuredAddress` for better parsing

**Recommendation:** Try the name-based filtering first - it should catch 90%+ of CrossFit/personal training gyms.

---

## Question 2: Cities by Population (200k, 150k, 100k or less, all > 3k)

### Sources for Population Data (NO API Calls)

**Primary Source: U.S. Census Bureau**
- ✅ **FREE** - Public datasets
- ✅ **Authoritative** - Official government data
- ✅ **Downloadable CSV** - No API key needed
- ✅ **2020 Decennial Census + 2023 estimates**

**Cross-Validation Sources:**

1. **U.S. Census Bureau** (Primary)
   - Source: census.gov/programs-surveys/popest
   - Data: 2020-2023 city/town estimates
   - Format: CSV download

2. **World Population Review**
   - Source: worldpopulationreview.com/us-cities/tx-cities
   - Note: Requires HTML parsing (can add BeautifulSoup)

3. **Population.us**
   - Source: population.us/tx/
   - Note: Requires web scraping

4. **USAFacts**
   - Source: usafacts.org (Census data aggregator)
   - Note: Requires registration for full data

5. **Wikipedia Texas Cities Lists**
   - Source: en.wikipedia.org/wiki/List_of_cities_in_Texas
   - Note: Semi-structured data, good for validation

### Solution: Created `get_city_populations.py`

This script:
1. Downloads Census Bureau CSV directly (no API)
2. Filters Texas cities >= 3,000 population
3. Creates three filtered lists:
   - 3,000 - 100,000 population
   - 3,000 - 150,000 population  
   - 3,000 - 200,000 population
4. Saves to `texas_cities_by_population.csv`

**To run:**
```bash
python get_city_populations.py
```

**Note:** For full cross-validation with 3 additional sources, you would need to add HTML parsing libraries (BeautifulSoup). The Census Bureau data alone is the most authoritative source.

---

## Question 3: Real Estate Data from HERE API

### HERE API Capabilities for Real Estate

**Short Answer: Limited**

**What HERE Places API CAN Provide:**
- ✅ Business POI data (gyms, restaurants, etc.)
- ✅ Address and location
- ✅ Business names and categories
- ✅ Basic contact info (sometimes)

**What HERE Places API CANNOT Provide:**
- ❌ **Properties for lease/rent** - Not in their dataset
- ❌ **Properties for sale** - Not in their dataset
- ❌ **Square footage** - Not available
- ❌ **Commercial real estate listings** - Not their focus
- ❌ **Lease rates/rent** - Not available
- ❌ **Sale prices** - Not available

### Alternative Data Sources for Real Estate

**For Commercial Real Estate (Gyms for Lease/Sale with Sq Ft):**

1. **LoopNet** (Most comprehensive)
   - Commercial real estate listings
   - Square footage included
   - Lease and sale listings
   - **Cost**: Varies, some free data, paid API available

2. **CoStar** (Industry standard)
   - Complete commercial property database
   - Square footage, lease rates, sale prices
   - **Cost**: Expensive (primarily for commercial users)

3. **Crexi**
   - Commercial real estate marketplace
   - Has API for listings
   - **Cost**: Contact for pricing

4. **Zillow Commercial** (Limited)
   - Some commercial listings
   - Square footage sometimes available
   - **Cost**: Paid API

5. **City-Government Permit Databases** (FREE but tedious)
   - Building permits show square footage
   - Public records from city websites
   - Requires manual scraping per city

### Recommendation

**For your use case (finding gym spaces for lease/sale):**

1. **Use HERE API** for finding existing gyms (what you're doing now)
2. **Use LoopNet** for finding available commercial spaces
   - Free search on loopnet.com
   - Filter by: "Retail" or "Industrial" 
   - Search terms: "gym", "fitness", or just browse available spaces
   - Square footage shown in listings

3. **Manual Research** might be most cost-effective:
   - LoopNet free search
   - Local commercial real estate agents
   - City economic development departments

**If you want to automate this**, I could create a script that:
- Scrapes LoopNet (with rate limiting)
- OR uses LoopNet API if available
- Filters for spaces suitable for gyms (retail/industrial, certain sq ft ranges)

Would you like me to explore LoopNet integration, or do you prefer to stick with HERE API for now?

---

## Summary Table

| Feature | HERE API | Census Bureau | LoopNet | Notes |
|---------|----------|---------------|---------|-------|
| **Gym Locations** | ✅ Yes | ❌ No | ❌ No | Current solution |
| **Gym Names** | ✅ Yes | ❌ No | ❌ No | We have this |
| **Gym Descriptions** | ⚠️ Limited | ❌ No | ❌ No | Can add to code |
| **City Populations** | ❌ No | ✅ Yes | ❌ No | Free CSV download |
| **Gyms for Sale** | ❌ No | ❌ No | ✅ Yes | Paid service |
| **Gyms for Lease** | ❌ No | ❌ No | ✅ Yes | Paid service |
| **Square Footage** | ❌ No | ❌ No | ✅ Yes | LoopNet has this |
| **Cost** | FREE | FREE | Paid | - |

