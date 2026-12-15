#!/usr/bin/env python3
"""Clean up the opening_hours column in the Excel file to make it human-readable."""

import pandas as pd
import json
from pathlib import Path

def parse_opening_hours(hours_data):
    """Parse opening hours data and return human-readable text."""
    if pd.isna(hours_data) or hours_data == '' or hours_data == '[]':
        return ''
    
    # If it's already a string, try to parse it
    if isinstance(hours_data, str):
        try:
            # Try to evaluate as Python literal (handles both single and double quotes)
            import ast
            data = ast.literal_eval(hours_data)
        except:
            # Can't parse, check if it already looks clean
            if ',' in hours_data or ':' in hours_data:
                # Already clean text like "Mon-Fri: 9-5"
                return hours_data
            # Give up and return empty
            return ''
    elif isinstance(hours_data, (list, dict)):
        data = hours_data
    else:
        return str(hours_data)
    
    # Extract readable text from HERE API format
    if isinstance(data, dict):
        # Check for 'text' field (standard HERE format)
        if 'text' in data:
            text_list = data['text']
            if isinstance(text_list, list):
                return '; '.join(text_list)
            return str(text_list)
        
        # No useful info
        return ''
    
    elif isinstance(data, list):
        # Could be list of dicts or list of text
        if not data:
            return ''
        
        # If list of dicts, extract 'text' from each
        if isinstance(data[0], dict):
            texts = []
            for item in data:
                if 'text' in item and isinstance(item['text'], list):
                    texts.extend(item['text'])
                elif 'text' in item:
                    texts.append(str(item['text']))
            return '; '.join(texts) if texts else ''
        
        # If list of text entries
        if isinstance(data[0], str):
            return '; '.join(data)
        
        return ''
    
    return ''

def clean_excel_opening_hours(input_file='texas_gym_analysis.xlsx', output_file='texas_gym_analysis_cleaned.xlsx'):
    """Clean the opening_hours column in the Excel file."""
    
    print(f"Reading {input_file}...")
    
    # Read both sheets
    df_towns = pd.read_excel(input_file, sheet_name='towns_summary')
    df_gyms = pd.read_excel(input_file, sheet_name='gyms')
    
    print(f"Found {len(df_gyms)} gyms")
    
    # Clean opening_hours column
    print("Cleaning opening_hours column...")
    
    # Parse the opening_hours and create clean version
    df_gyms['opening_hours_clean'] = df_gyms['opening_hours'].apply(parse_opening_hours)
    
    # Replace the original column
    df_gyms['opening_hours'] = df_gyms['opening_hours_clean']
    df_gyms = df_gyms.drop(columns=['opening_hours_clean'])
    
    # Show sample of cleaned data
    print("\nSample of cleaned opening_hours:")
    sample = df_gyms[df_gyms['opening_hours'] != ''][['gym_name', 'opening_hours']].head(10)
    print(sample.to_string(index=False))
    
    # Save to new Excel file
    print(f"\nSaving to {output_file}...")
    with pd.ExcelWriter(output_file, engine='openpyxl') as writer:
        df_towns.to_excel(writer, sheet_name='towns_summary', index=False)
        df_gyms.to_excel(writer, sheet_name='gyms', index=False)
    
    print(f"[+] Cleaned Excel file saved as {output_file}")
    print(f"  Towns: {len(df_towns)}")
    print(f"  Gyms: {len(df_gyms)}")
    
    # Also update the original file
    update_original = input("\nUpdate the original file too? (y/n): ").strip().lower()
    if update_original == 'y':
        print(f"Updating {input_file}...")
        with pd.ExcelWriter(input_file, engine='openpyxl') as writer:
            df_towns.to_excel(writer, sheet_name='towns_summary', index=False)
            df_gyms.to_excel(writer, sheet_name='gyms', index=False)
        print(f"[+] Original file updated")

if __name__ == '__main__':
    clean_excel_opening_hours()

