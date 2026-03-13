import pdfplumber
import json
import re

pdf_path = 'data/2024-NAMCS-HC-Component-Codebook.pdf'

def parse_codebook():
    """Extract and parse the codebook from PDF"""
    codebook = {}
    
    with pdfplumber.open(pdf_path) as pdf:
        # First, extract table data from page 1
        page1_tables = pdf.pages[0].extract_tables()
        
        if page1_tables:
            table = page1_tables[0]
            # Process table rows
            for row in table[1:]:  # Skip header
                if row and len(row) >= 2 and row[1]:  # Has variable name
                    item_no = row[0].strip() if row[0] else ""
                    var_name = row[1].strip() if row[1] else ""
                    description = row[2].strip() if row[2] else ""
                    values = row[5].strip() if len(row) > 5 and row[5] else ""
                    notes = row[7].strip() if len(row) > 7 and row[7] else ""
                    
                    if var_name:
                        codebook[var_name] = {
                            'item_number': item_no,
                            'variable_name': var_name,
                            'description': description,
                            'codes': parse_codes(values),
                            'notes': notes
                        }
        
        # Extract and parse text from pages 2-3 for remaining variables
        for page_num in range(1, len(pdf.pages)):
            page_text = pdf.pages[page_num].extract_text()
            # Parse text-based variable definitions
            parse_text_variables(page_text, codebook)
    
    return codebook

def parse_text_variables(text, codebook):
    """Parse variable definitions from raw text format"""
    if not text:
        return
    
    # Split the text into sections by item numbers (look for lines like "5 MONTH")
    # Pattern: number followed by whitespace and variable name
    item_pattern = r'^(\d+)\s+([A-Z_]+)\s+'
    
    lines = text.split('\n')
    current_item = None
    current_var_name = None
    current_description = []
    current_codes = {}
    collecting_codes = False
    
    for line in lines:
        line_stripped = line.strip()
        if not line_stripped:
            continue
        
        # Check if this line starts a new item
        item_match = re.match(item_pattern, line_stripped)
        if item_match:
            # Save previous item if exists
            if current_var_name and current_var_name not in codebook:
                codebook[current_var_name] = {
                    'item_number': current_item,
                    'variable_name': current_var_name,
                    'description': ' '.join(current_description),
                    'codes': current_codes
                }
            
            # Start new item
            current_item = item_match.group(1)
            current_var_name = item_match.group(2)
            current_description = [line_stripped.split(current_var_name, 1)[1].strip()]
            current_codes = {}
            collecting_codes = False
        
        elif current_var_name and line_stripped:
            # Check if this line contains code definitions (contains '=' or patterns like "Values from")
            if '=' in line_stripped and ('Missing' in line_stripped or 'older' in line_stripped or 
                                         any(c.isdigit() for c in line_stripped)):
                collecting_codes = True
                # Parse the code
                parse_code_line(line_stripped, current_codes)
            elif collecting_codes and line_stripped and ('=' in line_stripped or 
                   (line_stripped[0].isdigit() and ('=' in line_stripped or ':' in line_stripped))):
                parse_code_line(line_stripped, current_codes)
            elif not collecting_codes or (line_stripped and not any(c in line_stripped for c in ['=', '-', 'Range'])):
                # Part of description
                if not line_stripped.startswith(('-', '=')):
                    current_description.append(line_stripped)
            else:
                # Code-like line
                if line_stripped and any(c in line_stripped for c in ['=', 'Missing', 'Range']):
                    collecting_codes = True
                    parse_code_line(line_stripped, current_codes)
    
    # Save last item
    if current_var_name and current_var_name not in codebook:
        codebook[current_var_name] = {
            'item_number': current_item,
            'variable_name': current_var_name,
            'description': ' '.join(current_description),
            'codes': current_codes
        }

def parse_code_line(line, codes_dict):
    """Parse a single line containing code definitions"""
    line = line.strip()
    
    # Handle lines like "-9 = Missing"
    if '=' in line:
        parts = line.split('=', 1)
        code_val = parts[0].strip()
        meaning = parts[1].strip()
        codes_dict[code_val] = meaning
    
    # Handle patterns like "1 = Male" when split incorrectly
    elif re.match(r'^[0-9]+\s+[A-Z]', line):
        match = re.match(r'^([0-9]+)\s+(.+)$', line)
        if match:
            codes_dict[match.group(1)] = match.group(2)

def parse_codes(code_string):
    """Parse the code definitions from a string"""
    if not code_string:
        return {}
    
    codes = {}
    lines = code_string.split('\n')
    
    for line in lines:
        line = line.strip()
        if not line:
            continue
        
        if '=' in line:
            parts = line.split('=', 1)
            code_val = parts[0].strip()
            meaning = parts[1].strip()
            codes[code_val] = meaning
        elif 'Range' in line or 'Values' in line:
            # Keep range information
            codes['_note'] = line
    
    return codes

# Run the extraction
codebook = parse_codebook()

# Display results
print("="*80)
print("EXTRACTED CODEBOOK DATA")
print("="*80)
print(f"\nTotal variables extracted: {len(codebook)}\n")

# Display each variable
for item_num in sorted([v.get('item_number', '999') for v in codebook.values() if v.get('item_number')]):
    # Find variable with this item number
    var_info = None
    var_name = None
    for vname, vinfo in codebook.items():
        if vinfo.get('item_number') == item_num:
            var_name = vname
            var_info = vinfo
            break
    
    if var_info:
        print(f"\n[Item {item_num}] Variable: {var_name}")
        if var_info.get('description'):
            print(f"  Description: {var_info['description']}")
        
        codes = var_info.get('codes', {})
        if codes:
            print(f"  Codes:")
            # Sort codes by trying to convert to int first
            sorted_codes = []
            for code in codes.keys():
                if code.startswith('_'):
                    continue
                try:
                    sorted_codes.append((int(code), code))
                except:
                    sorted_codes.append((float('inf'), code))
            
            sorted_codes.sort()
            for _, code in sorted_codes:
                meaning = codes[code]
                print(f"    {code}: {meaning}")

# Save to JSON file
with open('codebook_extracted.json', 'w') as f:
    serializable_codebook = {}
    for var_name, var_info in codebook.items():
        serializable_codebook[var_name] = {
            'item_number': str(var_info.get('item_number', '')),
            'variable_name': var_info.get('variable_name', ''),
            'description': var_info.get('description', ''),
            'codes': var_info.get('codes', {})
        }
    json.dump(serializable_codebook, f, indent=2)
    print(f"\n\nCodebook saved to codebook_extracted.json")

# Also print the raw codebook as Python code
print("\n\n" + "="*80)
print("PYTHON DICTIONARY FORMAT")
print("="*80)
print("\ncodebook = " + repr(codebook))
