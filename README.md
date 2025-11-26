"""
Dataset README
"""
# Facebook Ads Dataset (Synthetic)


This folder contains:
- **sample_fb_ads.csv** — a trimmed mini dataset for agent testing.


## Columns (Typical)
- date
- campaign_name
- adset_name
- creative_id
- spend
- clicks
- impressions
- ctr
- cpc
- roas


## Notes
- Full dataset path should be set via DATA_CSV env variable.
- Sample dataset is used when `use_sample_data = true` in config.