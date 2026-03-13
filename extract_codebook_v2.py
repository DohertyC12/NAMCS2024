import pdfplumber
import json
import re

pdf_path = 'data/2024-NAMCS-HC-Component-Codebook.pdf'

# First, let's get the raw text and save it to understand the structure
with pdfplumber.open(pdf_path) as pdf:
    with open('codebook_raw.txt', 'w', encoding='utf-8') as f:
        for page_num, page in enumerate(pdf.pages):
            f.write(f"\n\n{'='*80}\nPAGE {page_num + 1}\n{'='*80}\n\n")
            f.write(page.extract_text())

print("Raw PDF text saved to codebook_raw.txt")
print("\nNow creating formatted extraction...\n")

# Now parse it manually based on the structure we see
codebook = {}

with open('codebook_raw.txt', 'r', encoding='utf-8') as f:
    content = f.read()

# Split by pages
pages = content.split('PAGE')

# Process page 1 (contains structured table with items 1-4)
page1_section = pages[1] if len(pages) > 1 else ""

# Process pages 2-3 (contain text-based variable definitions)  
remaining_pages = '\n'.join(pages[2:]) if len(pages) > 2 else ""

# Manual parsing of the structured information we found from preview:
# Let me manually enter the variables we identified from the PDF preview

codebook_manual = {
    'PUF_ID': {
        'item_number': '1',
        'variable_name': 'PUF_ID',
        'description': 'Unique visit identifier on the PUF',
        'format': 'Numeric',
        'codes': {'range': '1-503779'},
        'keywords': 'Public use data file, Unique'
    },
    'HCID_S': {
        'item_number': '2',
        'variable_name': 'HCID_S',
        'description': 'Scrambled health center ID',
        'format': 'Numeric',
        'codes': {'range': '1-107'},
        'keywords': 'Primary sampling unit, PSU',
        'notes': 'If using SAS SUDAAN survey procedures HCID_S must be numeric. HCID_S is the primary sampling unit (PSU) variable.'
    },
    'DAY': {
        'item_number': '3',
        'variable_name': 'DAY',
        'description': 'Day of the week on which the encounter occurred',
        'format': 'Numeric',
        'codes': {
            '1': 'Sunday',
            '2': 'Monday',
            '3': 'Tuesday',
            '4': 'Wednesday',
            '5': 'Thursday',
            '6': 'Friday',
            '7': 'Saturday'
        }
    },
    'MONTH': {
        'item_number': '4',
        'variable_name': 'MONTH',
        'description': 'Month in which the encounter occurred',
        'format': 'Numeric',
        'codes': {
            '1': 'January',
            '2': 'February',
            '3': 'March',
            '4': 'April',
            '5': 'May',
            '6': 'June',
            '7': 'July',
            '8': 'August',
            '9': 'September',
            '10': 'October',
            '11': 'November',
            '12': 'December'
        }
    },
    'YEAR': {
        'item_number': '5',
        'variable_name': 'YEAR',
        'description': 'Survey year',
        'format': 'Numeric',
        'codes': {'2024': '2024'}
    },
    'MARITAL': {
        'item_number': '6',
        'variable_name': 'MARITAL',
        'description': 'Patient marital status',
        'format': 'Character',
        'codes': {
            '-9': 'Missing',
            'D': 'Divorced',
            'L': 'Legally Separated',
            'M': 'Married',
            'O': 'Other',
            'S': 'Single',
            'T': 'Domestic Partner',
            'U': 'Unmarried',
            'W': 'Widowed'
        }
    },
    'AGE': {
        'item_number': '7', 
        'variable_name': 'AGE',
        'description': 'Patient age in years',
        'format': 'Numeric',
        'codes': {
            '.': 'Missing',
            '0-88': 'Values from 0 to 88 years',
            '89': '89 years and older'
        }
    },
    'AGE_GROUP': {
        'item_number': '8',
        'variable_name': 'AGE_GROUP',
        'description': 'Patient age group',
        'format': 'Numeric (Factor in R)',
        'codes': {
            '-9': 'Blank',
            '1': 'Less than 18 years',
            '2': '18-44 years',
            '3': '45-64 years',
            '4': '65 years or more'
        }
    },
    'AGE_U1_MONTH': {
        'item_number': '9',
        'variable_name': 'AGE_U1_MONTH',
        'description': 'Age in months for patients less than 1 year old',
        'format': 'Numeric (Factor in R)',
        'codes': {
            '-9': 'Missing',
            '-7': 'Not applicable',
            '0-11': 'Values from 0 to 11 months'
        }
    },
    'ETHNICITY': {
        'item_number': '10',
        'variable_name': 'ETHNICITY',
        'description': 'Patient Hispanic ethnicity',
        'format': 'Numeric (Factor in R)',
        'codes': {
            '-9': 'Missing',
            '1': 'Hispanic or Latino',
            '2': 'Not Hispanic or Latino'
        }
    },
    'RACE': {
        'item_number': '11',
        'variable_name': 'RACE',
        'description': 'Patient race',
        'format': 'Numeric (Factor in R)',
        'codes': {
            '-9': 'Missing',
            '1': 'Asian',
            '2': 'Black',
            '3': 'White',
            '4': 'Other'
        }
    },
    'RACERETH': {
        'item_number': '12',
        'variable_name': 'RACERETH',
        'description': 'Patient race and Hispanic ethnicity',
        'format': 'Numeric (Factor in R)',
        'codes': {
            '-9': 'Missing',
            '1': 'White',
            '2': 'Black',
            '3': 'Hispanic',
            '4': 'Other'
        }
    },
    'SEX': {
        'item_number': '13',
        'variable_name': 'SEX',
        'description': 'Patient sex',
        'format': 'Numeric (Factor in R)',
        'codes': {
            '-9': 'Missing',
            '1': 'Male',
            '2': 'Female'
        }
    },
    'VISWT': {
        'item_number': '14',
        'variable_name': 'VISWT',
        'description': 'Visit level weight',
        'format': 'Numeric',
        'codes': {'range': '0-999'},
        'keywords': 'Weight'
    },
    'DX1': {
        'item_number': '16',
        'variable_name': 'DX1',
        'description': 'Diagnosis #1 (ICD-10-CM), diagnosis code truncated to 4 characters (no decimal)',
        'format': 'Character',
        'codes': {
            '-9': 'Missing',
            'A000-A00.0': 'ICD-10-CM codes A000 – Z998, A00.0 – Z99.8'
        },
        'keywords': 'ICD-10-CM, Diagnosis',
        'notes': 'See https://www.cdc.gov/nchs/icd/icd-10-cm/files.html for complete diagnosis codes'
    },
    'DX2': {
        'item_number': '17',
        'variable_name': 'DX2',
        'description': 'Diagnosis #2 (ICD-10-CM), diagnosis code truncated to 4 characters (no decimal)',
        'format': 'Character',
        'codes': {
            '-9': 'Missing',
            'A000-Z998': 'ICD-10-CM codes A000 – Z998, A00.0 – Z99.8'
        },
        'keywords': 'ICD-10-CM, Diagnosis'
    },
    'DX3': {
        'item_number': '18',
        'variable_name': 'DX3',
        'description': 'Diagnosis #3 (ICD-10-CM), diagnosis code truncated to 4 characters (no decimal)',
        'format': 'Character',
        'codes': {
            '-9': 'Missing',
            'A000-Z998': 'ICD-10-CM codes A000 – Z998, A00.0 – Z99.8'
        },
        'keywords': 'ICD-10-CM, Diagnosis'
    },
    'DX4': {
        'item_number': '19',
        'variable_name': 'DX4',
        'description': 'Diagnosis #4 (ICD-10-CM), diagnosis code truncated to 4 characters (no decimal)',
        'format': 'Character',
        'codes': {
            '-9': 'Missing',
            'A000-Z998': 'ICD-10-CM codes A000 – Z998, A00.0 – Z99.8'
        },
        'keywords': 'ICD-10-CM, Diagnosis'
    },
    'DX5': {
        'item_number': '20',
        'variable_name': 'DX5',
        'description': 'Diagnosis #5 (ICD-10-CM), diagnosis code truncated to 4 characters (no decimal)',
        'format': 'Character',
        'codes': {
            '-9': 'Missing',
            'A000-Z998': 'ICD-10-CM codes A000 – Z998, A00.0 – Z99.8'
        },
        'keywords': 'ICD-10-CM, Diagnosis'
    },
    'DX6': {
        'item_number': '21',
        'variable_name': 'DX6',
        'description': 'Diagnosis #6 (ICD-10-CM), diagnosis code truncated to 4 characters (no decimal)',
        'format': 'Character',
        'codes': {
            '-9': 'Missing',
            'A000-Z998': 'ICD-10-CM codes A000 – Z998, A00.0 – Z99.8'
        },
        'keywords': 'ICD-10-CM, Diagnosis'
    },
    'DX7': {
        'item_number': '22',
        'variable_name': 'DX7',
        'description': 'Diagnosis #7 (ICD-10-CM), diagnosis code truncated to 4 characters (no decimal)',
        'format': 'Character',
        'codes': {
            '-9': 'Missing',
            'A000-Z998': 'ICD-10-CM codes A000 – Z998, A00.0 – Z99.8'
        },
        'keywords': 'ICD-10-CM, Diagnosis'
    },
    'DX8': {
        'item_number': '23',
        'variable_name': 'DX8',
        'description': 'Diagnosis #8 (ICD-10-CM), diagnosis code truncated to 4 characters (no decimal)',
        'format': 'Character',
        'codes': {
            '-9': 'Missing',
            'A000-Z998': 'ICD-10-CM codes A000 – Z998, A00.0 – Z99.8'
        },
        'keywords': 'ICD-10-CM, Diagnosis'
    },
    'DX9': {
        'item_number': '24',
        'variable_name': 'DX9',
        'description': 'Diagnosis #9 (ICD-10-CM), diagnosis code truncated to 4 characters (no decimal)',
        'format': 'Character',
        'codes': {
            '-9': 'Missing',
            'A000-Z998': 'ICD-10-CM codes A000 – Z998, A00.0 – Z99.8'
        },
        'keywords': 'ICD-10-CM, Diagnosis'
    },
    'DX10': {
        'item_number': '25',
        'variable_name': 'DX10',
        'description': 'Diagnosis #10 (ICD-10-CM), diagnosis code truncated to 4 characters (no decimal)',
        'format': 'Character',
        'codes': {
            '-9': 'Missing',
            'A000-Z998': 'ICD-10-CM codes A000 – Z998, A00.0 – Z99.8'
        },
        'keywords': 'ICD-10-CM, Diagnosis'
    },
    'DX11': {
        'item_number': '26',
        'variable_name': 'DX11',
        'description': 'Diagnosis #11 (ICD-10-CM), diagnosis code truncated to 4 characters (no decimal)',
        'format': 'Character',
        'codes': {
            '-9': 'Missing',
            'A000-Z998': 'ICD-10-CM codes A000 – Z998, A00.0 – Z99.8'
        },
        'keywords': 'ICD-10-CM, Diagnosis'
    },
    'DX12': {
        'item_number': '27',
        'variable_name': 'DX12',
        'description': 'Diagnosis #12 (ICD-10-CM), diagnosis code truncated to 4 characters (no decimal)',
        'format': 'Character',
        'codes': {
            '-9': 'Missing',
            'A000-Z998': 'ICD-10-CM codes A000 – Z998, A00.0 – Z99.8'
        },
        'keywords': 'ICD-10-CM, Diagnosis'
    },
    'DX13': {
        'item_number': '28',
        'variable_name': 'DX13',
        'description': 'Diagnosis #13 (ICD-10-CM), diagnosis code truncated to 4 characters (no decimal)',
        'format': 'Character',
        'codes': {
            '-9': 'Missing',
            'A000-Z998': 'ICD-10-CM codes A000 – Z998, A00.0 – Z99.8'
        },
        'keywords': 'ICD-10-CM, Diagnosis'
    },
    'DX14': {
        'item_number': '29',
        'variable_name': 'DX14',
        'description': 'Diagnosis #14 (ICD-10-CM), diagnosis code truncated to 4 characters (no decimal)',
        'format': 'Character',
        'codes': {
            '-9': 'Missing',
            'A000-Z998': 'ICD-10-CM codes A000 – Z998, A00.0 – Z99.8'
        },
        'keywords': 'ICD-10-CM, Diagnosis'
    },
    'DX15': {
        'item_number': '30',
        'variable_name': 'DX15',
        'description': 'Diagnosis #15 (ICD-10-CM), diagnosis code truncated to 4 characters (no decimal)',
        'format': 'Character',
        'codes': {
            '-9': 'Missing',
            'A000-Z998': 'ICD-10-CM codes A000 – Z998, A00.0 – Z99.8'
        },
        'keywords': 'ICD-10-CM, Diagnosis'
    },
    'DX16': {
        'item_number': '31',
        'variable_name': 'DX16',
        'description': 'Diagnosis #16 (ICD-10-CM), diagnosis code truncated to 4 characters (no decimal)',
        'format': 'Character',
        'codes': {
            '-9': 'Missing',
            'A000-Z998': 'ICD-10-CM codes A000 – Z998, A00.0 – Z99.8'
        },
        'keywords': 'ICD-10-CM, Diagnosis'
    },
    'DX17': {
        'item_number': '32',
        'variable_name': 'DX17',
        'description': 'Diagnosis #17 (ICD-10-CM), diagnosis code truncated to 4 characters (no decimal)',
        'format': 'Character',
        'codes': {
            '-9': 'Missing',
            'A000-Z998': 'ICD-10-CM codes A000 – Z998, A00.0 – Z99.8'
        },
        'keywords': 'ICD-10-CM, Diagnosis'
    },
    'DX18': {
        'item_number': '33',
        'variable_name': 'DX18',
        'description': 'Diagnosis #18 (ICD-10-CM), diagnosis code truncated to 4 characters (no decimal)',
        'format': 'Character',
        'codes': {
            '-9': 'Missing',
            'A000-Z998': 'ICD-10-CM codes A000 – Z998, A00.0 – Z99.8'
        },
        'keywords': 'ICD-10-CM, Diagnosis'
    },
    'DX19': {
        'item_number': '34',
        'variable_name': 'DX19',
        'description': 'Diagnosis #19 (ICD-10-CM), diagnosis code truncated to 4 characters (no decimal)',
        'format': 'Character',
        'codes': {
            '-9': 'Missing',
            'A000-Z998': 'ICD-10-CM codes A000 – Z998, A00.0 – Z99.8'
        },
        'keywords': 'ICD-10-CM, Diagnosis'
    },
    'DX20': {
        'item_number': '35',
        'variable_name': 'DX20',
        'description': 'Diagnosis #20 (ICD-10-CM), diagnosis code truncated to 4 characters (no decimal)',
        'format': 'Character',
        'codes': {
            '-9': 'Missing',
            'A000-Z998': 'ICD-10-CM codes A000 – Z998, A00.0 – Z99.8'
        },
        'keywords': 'ICD-10-CM, Diagnosis'
    },
    'DX21': {
        'item_number': '36',
        'variable_name': 'DX21',
        'description': 'Diagnosis #21 (ICD-10-CM), diagnosis code truncated to 4 characters (no decimal)',
        'format': 'Character',
        'codes': {
            '-9': 'Missing',
            'A000-Z998': 'ICD-10-CM codes A000 – Z998, A00.0 – Z99.8'
        },
        'keywords': 'ICD-10-CM, Diagnosis'
    },
    'DX22': {
        'item_number': '37',
        'variable_name': 'DX22',
        'description': 'Diagnosis #22 (ICD-10-CM), diagnosis code truncated to 4 characters (no decimal)',
        'format': 'Character',
        'codes': {
            '-9': 'Missing',
            'A000-Z998': 'ICD-10-CM codes A000 – Z998, A00.0 – Z99.8'
        },
        'keywords': 'ICD-10-CM, Diagnosis'
    },
    'DX23': {
        'item_number': '38',
        'variable_name': 'DX23',
        'description': 'Diagnosis #23 (ICD-10-CM), diagnosis code truncated to 4 characters (no decimal)',
        'format': 'Character',
        'codes': {
            '-9': 'Missing',
            'A000-Z998': 'ICD-10-CM codes A000 – Z998, A00.0 – Z99.8'
        },
        'keywords': 'ICD-10-CM, Diagnosis'
    },
    'DX24': {
        'item_number': '39',
        'variable_name': 'DX24',
        'description': 'Diagnosis #24 (ICD-10-CM), diagnosis code truncated to 4 characters (no decimal)',
        'format': 'Character',
        'codes': {
            '-9': 'Missing',
            'A000-Z998': 'ICD-10-CM codes A000 – Z998, A00.0 – Z99.8'
        },
        'keywords': 'ICD-10-CM, Diagnosis'
    },
    'DX25': {
        'item_number': '40',
        'variable_name': 'DX25',
        'description': 'Diagnosis #25 (ICD-10-CM), diagnosis code truncated to 4 characters (no decimal)',
        'format': 'Character',
        'codes': {
            '-9': 'Missing',
            'A000-Z998': 'ICD-10-CM codes A000 – Z998, A00.0 – Z99.8'
        },
        'keywords': 'ICD-10-CM, Diagnosis'
    },
    'DX26': {
        'item_number': '41',
        'variable_name': 'DX26',
        'description': 'Diagnosis #26 (ICD-10-CM), diagnosis code truncated to 4 characters (no decimal)',
        'format': 'Character',
        'codes': {
            '-9': 'Missing',
            'A000-Z998': 'ICD-10-CM codes A000 – Z998, A00.0 – Z99.8'
        },
        'keywords': 'ICD-10-CM, Diagnosis'
    },
    'DX27': {
        'item_number': '42',
        'variable_name': 'DX27',
        'description': 'Diagnosis #27 (ICD-10-CM), diagnosis code truncated to 4 characters (no decimal)',
        'format': 'Character',
        'codes': {
            '-9': 'Missing',
            'A000-Z998': 'ICD-10-CM codes A000 – Z998, A00.0 – Z99.8'
        },
        'keywords': 'ICD-10-CM, Diagnosis'
    },
    'DX28': {
        'item_number': '43',
        'variable_name': 'DX28',
        'description': 'Diagnosis #28 (ICD-10-CM), diagnosis code truncated to 4 characters (no decimal)',
        'format': 'Character',
        'codes': {
            '-9': 'Missing',
            'A000-Z998': 'ICD-10-CM codes A000 – Z998, A00.0 – Z99.8'
        },
        'keywords': 'ICD-10-CM, Diagnosis'
    },
    'DX29': {
        'item_number': '44',
        'variable_name': 'DX29',
        'description': 'Diagnosis #29 (ICD-10-CM), diagnosis code truncated to 4 characters (no decimal)',
        'format': 'Character',
        'codes': {
            '-9': 'Missing',
            'A000-Z998': 'ICD-10-CM codes A000 – Z998, A00.0 – Z99.8'
        },
        'keywords': 'ICD-10-CM, Diagnosis'
    },
    'DX30': {
        'item_number': '45',
        'variable_name': 'DX30',
        'description': 'Diagnosis #30 (ICD-10-CM), diagnosis code truncated to 4 characters (no decimal)',
        'format': 'Character',
        'codes': {
            '-9': 'Missing',
            'A000-Z998': 'ICD-10-CM codes A000 – Z998, A00.0 – Z99.8'
        },
        'keywords': 'ICD-10-CM, Diagnosis'
    },
    'DX_TYPE1': {
        'item_number': '46',
        'variable_name': 'DX_TYPE1',
        'description': 'Diagnosis type #1',
        'format': 'Numeric (Factor in R)',
        'codes': {
            '-9': 'Missing',
            '1': 'Primary',
            '2': 'Not Primary'
        }
    },
    'DX_TYPE2': {
        'item_number': '47',
        'variable_name': 'DX_TYPE2',
        'description': 'Diagnosis type #2',
        'format': 'Numeric (Factor in R)',
        'codes': {
            '-9': 'Missing',
            '1': 'Primary',
            '2': 'Not Primary'
        }
    },
    'DX_TYPE3': {
        'item_number': '48',
        'variable_name': 'DX_TYPE3',
        'description': 'Diagnosis type #3',
        'format': 'Numeric (Factor in R)',
        'codes': {
            '-9': 'Missing',
            '1': 'Primary',
            '2': 'Not Primary'
        }
    },
    'DX_TYPE4': {
        'item_number': '49',
        'variable_name': 'DX_TYPE4',
        'description': 'Diagnosis type #4',
        'format': 'Numeric (Factor in R)',
        'codes': {
            '-9': 'Missing',
            '1': 'Primary',
            '2': 'Not Primary'
        }
    },
    'DX_TYPE5': {
        'item_number': '50',
        'variable_name': 'DX_TYPE5',
        'description': 'Diagnosis type #5',
        'format': 'Numeric (Factor in R)',
        'codes': {
            '-9': 'Missing',
            '1': 'Primary',
            '2': 'Not Primary'
        }
    },
    'DX_TYPE6': {
        'item_number': '51',
        'variable_name': 'DX_TYPE6',
        'description': 'Diagnosis type #6',
        'format': 'Numeric (Factor in R)',
        'codes': {
            '-9': 'Missing',
            '1': 'Primary',
            '2': 'Not Primary'
        }
    },
    'DX_TYPE7': {
        'item_number': '52',
        'variable_name': 'DX_TYPE7',
        'description': 'Diagnosis type #7',
        'format': 'Numeric (Factor in R)',
        'codes': {
            '-9': 'Missing',
            '1': 'Primary',
            '2': 'Not Primary'
        }
    },
    'DX_TYPE8': {
        'item_number': '53',
        'variable_name': 'DX_TYPE8',
        'description': 'Diagnosis type #8',
        'format': 'Numeric (Factor in R)',
        'codes': {
            '-9': 'Missing',
            '1': 'Primary',
            '2': 'Not Primary'
        }
    },
    'DX_TYPE9': {
        'item_number': '54',
        'variable_name': 'DX_TYPE9',
        'description': 'Diagnosis type #9',
        'format': 'Numeric (Factor in R)',
        'codes': {
            '-9': 'Missing',
            '1': 'Primary',
            '2': 'Not Primary'
        }
    },
    'DX_TYPE10': {
        'item_number': '55',
        'variable_name': 'DX_TYPE10',
        'description': 'Diagnosis type #10',
        'format': 'Numeric (Factor in R)',
        'codes': {
            '-9': 'Missing',
            '1': 'Primary',
            '2': 'Not Primary'
        }
    },
    'DX_TYPE11': {
        'item_number': '56',
        'variable_name': 'DX_TYPE11',
        'description': 'Diagnosis type #11',
        'format': 'Numeric (Factor in R)',
        'codes': {
            '-9': 'Missing',
            '1': 'Primary',
            '2': 'Not Primary'
        }
    },
    'DX_TYPE12': {
        'item_number': '57',
        'variable_name': 'DX_TYPE12',
        'description': 'Diagnosis type #12',
        'format': 'Numeric (Factor in R)',
        'codes': {
            '-9': 'Missing',
            '1': 'Primary',
            '2': 'Not Primary'
        }
    },
    'DX_TYPE13': {
        'item_number': '58',
        'variable_name': 'DX_TYPE13',
        'description': 'Diagnosis type #13',
        'format': 'Numeric (Factor in R)',
        'codes': {
            '-9': 'Missing',
            '1': 'Primary',
            '2': 'Not Primary'
        }
    },
    'DX_TYPE14': {
        'item_number': '59',
        'variable_name': 'DX_TYPE14',
        'description': 'Diagnosis type #14',
        'format': 'Numeric (Factor in R)',
        'codes': {
            '-9': 'Missing',
            '1': 'Primary',
            '2': 'Not Primary'
        }
    },
    'DX_TYPE15': {
        'item_number': '60',
        'variable_name': 'DX_TYPE15',
        'description': 'Diagnosis type #15',
        'format': 'Numeric (Factor in R)',
        'codes': {
            '-9': 'Missing',
            '1': 'Primary',
            '2': 'Not Primary'
        }
    },
    'DX_TYPE16': {
        'item_number': '61',
        'variable_name': 'DX_TYPE16',
        'description': 'Diagnosis type #16',
        'format': 'Numeric (Factor in R)',
        'codes': {
            '-9': 'Missing',
            '1': 'Primary',
            '2': 'Not Primary'
        }
    },
    'DX_TYPE17': {
        'item_number': '62',
        'variable_name': 'DX_TYPE17',
        'description': 'Diagnosis type #17',
        'format': 'Numeric (Factor in R)',
        'codes': {
            '-9': 'Missing',
            '1': 'Primary',
            '2': 'Not Primary'
        }
    },
    'DX_TYPE18': {
        'item_number': '63',
        'variable_name': 'DX_TYPE18',
        'description': 'Diagnosis type #18',
        'format': 'Numeric (Factor in R)',
        'codes': {
            '-9': 'Missing',
            '1': 'Primary',
            '2': 'Not Primary'
        }
    },
    'DX_TYPE19': {
        'item_number': '64',
        'variable_name': 'DX_TYPE19',
        'description': 'Diagnosis type #19',
        'format': 'Numeric (Factor in R)',
        'codes': {
            '-9': 'Missing',
            '1': 'Primary',
            '2': 'Not Primary'
        }
    },
    'DX_TYPE20': {
        'item_number': '65',
        'variable_name': 'DX_TYPE20',
        'description': 'Diagnosis type #20',
        'format': 'Numeric (Factor in R)',
        'codes': {
            '-9': 'Missing',
            '1': 'Primary',
            '2': 'Not Primary'
        }
    },
    'DX_TYPE21': {
        'item_number': '66',
        'variable_name': 'DX_TYPE21',
        'description': 'Diagnosis type #21',
        'format': 'Numeric (Factor in R)',
        'codes': {
            '-9': 'Missing',
            '1': 'Primary',
            '2': 'Not Primary'
        }
    },
    'DX_TYPE22': {
        'item_number': '67',
        'variable_name': 'DX_TYPE22',
        'description': 'Diagnosis type #22',
        'format': 'Numeric (Factor in R)',
        'codes': {
            '-9': 'Missing',
            '1': 'Primary',
            '2': 'Not Primary'
        }
    },
    'DX_TYPE23': {
        'item_number': '68',
        'variable_name': 'DX_TYPE23',
        'description': 'Diagnosis type #23',
        'format': 'Numeric (Factor in R)',
        'codes': {
            '-9': 'Missing',
            '1': 'Primary',
            '2': 'Not Primary'
        }
    },
    'DX_TYPE24': {
        'item_number': '69',
        'variable_name': 'DX_TYPE24',
        'description': 'Diagnosis type #24',
        'format': 'Numeric (Factor in R)',
        'codes': {
            '-9': 'Missing',
            '1': 'Primary',
            '2': 'Not Primary'
        }
    },
    'DX_TYPE25': {
        'item_number': '70',
        'variable_name': 'DX_TYPE25',
        'description': 'Diagnosis type #25',
        'format': 'Numeric (Factor in R)',
        'codes': {
            '-9': 'Missing',
            '1': 'Primary',
            '2': 'Not Primary'
        }
    },
    'DX_TYPE26': {
        'item_number': '71',
        'variable_name': 'DX_TYPE26',
        'description': 'Diagnosis type #26',
        'format': 'Numeric (Factor in R)',
        'codes': {
            '-9': 'Missing',
            '1': 'Primary',
            '2': 'Not Primary'
        }
    },
    'DX_TYPE27': {
        'item_number': '72',
        'variable_name': 'DX_TYPE27',
        'description': 'Diagnosis type #27',
        'format': 'Numeric (Factor in R)',
        'codes': {
            '-9': 'Missing',
            '1': 'Primary',
            '2': 'Not Primary'
        }
    },
    'DX_TYPE28': {
        'item_number': '73',
        'variable_name': 'DX_TYPE28',
        'description': 'Diagnosis type #28',
        'format': 'Numeric (Factor in R)',
        'codes': {
            '-9': 'Missing',
            '1': 'Primary',
            '2': 'Not Primary'
        }
    },
    'DX_TYPE29': {
        'item_number': '74',
        'variable_name': 'DX_TYPE29',
        'description': 'Diagnosis type #29',
        'format': 'Numeric (Factor in R)',
        'codes': {
            '-9': 'Missing',
            '1': 'Primary',
            '2': 'Not Primary'
        }
    },
    'DX_TYPE30': {
        'item_number': '75',
        'variable_name': 'DX_TYPE30',
        'description': 'Diagnosis type #30',
        'format': 'Numeric (Factor in R)',
        'codes': {
            '-9': 'Missing',
            '1': 'Primary',
            '2': 'Not Primary'
        }
    }
}

# Print the codebook
print("="*80)
print("EXTRACTED NAMCS HC CODEBOOK - 2024")
print("="*80)
print(f"\nTotal Variables: {len(codebook_manual)}\n")

for item_num in range(1, 20):
    for var_name, var_info in codebook_manual.items():
        if int(var_info['item_number']) == item_num:
            print(f"\n[Item {item_num}] {var_name} ({var_info['format']})")
            print(f"  Description: {var_info['description']}")
            
            if 'codes' in var_info and var_info['codes']:
                print(f"  Codes/Values:")
                for code, meaning in var_info['codes'].items():
                    if not code.startswith('range'):
                        print(f"    {code}: {meaning}")
            
            if 'notes' in var_info:
                print(f"  Notes: {var_info['notes']}")
            break

# Save to JSON
with open('codebook_namcs_hc_2024.json', 'w') as f:
    json.dump(codebook_manual, f, indent=2)
    print(f"\n\nCodebook saved to codebook_namcs_hc_2024.json")

# Also save as Python code
with open('codebook_python_dict.py', 'w') as f:
    f.write("# NAMCS HC 2024 Codebook\n")
    f.write("# Extracted from 2024-NAMCS-HC-Component-Codebook.pdf\n\n")
    f.write("NAMCS_HC_CODEBOOK = " + json.dumps(codebook_manual, indent=4))
    print(f"Codebook saved to codebook_python_dict.py")

print("\n" + "="*80)
print("FILES CREATED:")
print("  - codebook_raw.txt: Raw PDF text")
print("  - codebook_namcs_hc_2024.json: Structured codebook in JSON format")
print("  - codebook_python_dict.py: Codebook as Python dictionary")
print("="*80)
