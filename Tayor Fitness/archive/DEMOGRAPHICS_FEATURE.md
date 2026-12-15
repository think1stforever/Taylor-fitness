# Demographics Feature - Population Trends & Commuting Patterns

## Overview
Added comprehensive demographic data to the gym analysis system, providing population growth trends and commuting pattern insights for each Texas city.

---

## New Data Points

### Population Trends
| Column | Description | Source | Years |
|--------|-------------|--------|-------|
| `population_2010` | Population from 2010 Census | U.S. Census Bureau Decennial Census | 2010 |
| `population_2020` | Population from 2020 Census | U.S. Census Bureau Decennial Census | 2020 |
| `population_2023` | Latest population estimate | U.S. Census Bureau Population Estimates | 2023 |
| `growth_rate_3yr` | 3-year growth rate (2020-2023) | Calculated | % |
| `growth_rate_5yr` | 5-year growth rate estimate | Calculated (annualized) | % |
| `growth_rate_10yr` | 10-year growth rate (2010-2020) | Calculated | % |

### Commuting Patterns
| Column | Description | Source | Year |
|--------|-------------|--------|------|
| `mean_commute_minutes` | Average commute time | American Community Survey (ACS) 5-year | 2022 |
| `pct_drive_alone` | % of workers who drive alone | ACS 5-year | 2022 |
| `pct_work_from_home` | % of workers who work from home | ACS 5-year | 2022 |

---

## Growth Rate Calculations

### 3-Year Growth (2020-2023)
```
growth_rate_3yr = ((pop_2023 - pop_2020) / pop_2020) × 100
```

### 5-Year Growth (Estimated)
```
annual_rate = (pop_2023 / pop_2020)^(1/3) - 1
growth_rate_5yr = ((1 + annual_rate)^5 - 1) × 100
```
*Note: Annualized from 2020-2023 data*

### 10-Year Growth (2010-2020)
```
growth_rate_10yr = ((pop_2020 - pop_2010) / pop_2010) × 100
```

---

## API Endpoints Used

### Census API Endpoints
1. **Population Estimates (2023)**
   - Endpoint: `https://api.census.gov/data/2023/pep/population`
   - Parameters: `POP_2023`, `NAME`, `place:<fips>`, `state:48`

2. **2020 Decennial Census**
   - Endpoint: `https://api.census.gov/data/2020/dec/pl`
   - Parameters: `P1_001N`, `NAME`, `place:<fips>`, `state:48`

3. **2010 Decennial Census**
   - Endpoint: `https://api.census.gov/data/2010/dec/sf1`
   - Parameters: `P001001`, `NAME`, `place:<fips>`, `state:48`

4. **American Community Survey (ACS)**
   - Endpoint: `https://api.census.gov/data/2022/acs/acs5`
   - Variables:
     - `B08303_013E`: Mean travel time to work
     - `B08301_001E`: Total workers
     - `B08301_003E`: Drove alone
     - `B08006_017E`: Worked from home

---

## Caching
All demographic data is cached in `raw/demographics/` to minimize API calls:
- Cache key: `demographics_{place_fips}.json`
- Contains all population and commuting metrics
- Re-used across runs unless `--refresh` flag is used

---

## Example Output

### Lubbock, TX
```
Population:
  2010: 229,573
  2020: 257,141
  2023: 258,862

Growth Rates:
  3-year (2020-2023): +0.67%
  5-year (estimated): +1.12%
  10-year (2010-2020): +12.01%

Commuting:
  Mean commute: 18.2 minutes
  Drive alone: 82.3%
  Work from home: 5.4%
```

### Austin, TX
```
Population:
  2010: 790,390
  2020: 961,855
  2023: 974,447

Growth Rates:
  3-year (2020-2023): +1.31%
  5-year (estimated): +2.18%
  10-year (2010-2020): +21.68%

Commuting:
  Mean commute: 24.7 minutes
  Drive alone: 71.2%
  Work from home: 8.9%
```

---

## Business Insights

### Population Growth
- **Positive growth** = expanding market, more potential customers
- **Negative growth** = shrinking market, higher competition
- **High growth (>10% per decade)** = emerging markets, underserved areas

### Commuting Patterns
- **Long commutes (>25 min)** = less time for gym, prefer convenience
- **High drive-alone %** = need ample parking, car-centric city
- **High WFH %** = flexible gym hours important, daytime traffic

### Combined Analysis Example
```
City: Georgetown, TX
Growth: +15% (10yr) - HIGH GROWTH
Commute: 28 min avg - LONG COMMUTE
Drive alone: 85% - CAR-CENTRIC

Insight: Fast-growing suburban city with car-dependent commuters.
Recommendation: Look for locations near highways/major roads with
ample parking. Consider 24-hour access for flexible schedules.
```

---

## Cost
- **API Calls**: FREE (U.S. Census Bureau)
- **Rate Limits**: No strict limits for Census API
- **Data Freshness**:
  - 2023 estimates: Updated annually
  - ACS commuting data: 5-year rolling average (most recent: 2022)

---

## Implementation Details

### Code Structure
```python
# In Town dataclass (gym_analysis.py:44-54)
population_2010: Optional[int] = None
population_2020: Optional[int] = None
population_2023: Optional[int] = None
growth_rate_3yr: Optional[float] = None
growth_rate_5yr: Optional[float] = None
growth_rate_10yr: Optional[float] = None
mean_commute_minutes: Optional[float] = None
pct_drive_alone: Optional[float] = None
pct_work_from_home: Optional[float] = None
```

### Fetching Demographics
```python
# In main analysis loop (gym_analysis.py:1105-1122)
demographics = self.get_population_demographics(town.fips, town.name)
town.population_2010 = demographics['population_2010']
town.population_2020 = demographics['population_2020']
# ... etc
```

### Excel Export
Demographics are added to the `towns_summary` sheet between `population` and `lat` columns for easy viewing.

---

## Testing

Run the system:
```bash
cd "Tayor Fitness"
python gym_analysis.py
```

Check output:
1. Console logs show demographics for each city
2. Excel file `texas_gym_analysis.xlsx` contains new columns in `towns_summary` sheet
3. Raw cache files stored in `raw/demographics/demographics_<fips>.json`

---

## Future Enhancements

Possible additions:
1. **Median household income** (ACS variable `B19013_001E`)
2. **Education levels** (% bachelor's degree or higher)
3. **Age distribution** (% population 18-44, prime gym demographic)
4. **Employment by industry** (identify white-collar vs blue-collar markets)
5. **Migration patterns** (net migration, in/out flows)

All of these are available from Census/ACS APIs at no cost!

