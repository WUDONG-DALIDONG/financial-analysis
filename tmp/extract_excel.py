import openpyxl
from datetime import datetime, timedelta
import json

EXCEL_FILE = "/home/dalidong/financial_analysis/财报分析.xlsm"
OUTPUT_FILE = "/home/dalidong/financial_analysis/tmp/excel_baseline.json"

def excel_date(serial):
    """Convert Excel date serial to YYYY-MM-DD"""
    return (datetime(1899, 12, 30) + timedelta(days=int(serial))).strftime("%Y-%m-%d")

# 加载工作簿
wb = openpyxl.load_workbook(EXCEL_FILE, data_only=True, keep_vba=True)
ws = wb["利润表,资产负债表,现金流量表"]

# 提取报告期日期（Row 5，D列起）
dates = []
col_idx = 4  # D列
date_row = 5
while True:
    cell = ws.cell(row=date_row, column=col_idx)
    if cell.value is None:
        break
    dates.append(excel_date(cell.value))
    col_idx += 1

print(f"Total report periods in Excel: {len(dates)}")
print(f"Date range: {dates[0]} ~ {dates[-1]}")
print(f"First 5 dates: {dates[:5]}")
print(f"Last 5 dates: {dates[-5:]}")

# 定义报表区域
sections = {
    "利润表": {"start_row": 7, "end_row": 84},
    "资产负债表": {"start_row": 85, "end_row": 266},
    "现金流量表": {"start_row": 267, "end_row": 390},
}

# 提取所有数据
baseline = {
    "metadata": {
        "symbol": "300498.SZ",
        "name": "温氏股份",
        "dates": dates,
        "total_periods": len(dates),
    },
    "sections": {}
}

for section_name, range_info in sections.items():
    print(f"\nExtracting {section_name} (rows {range_info['start_row']}-{range_info['end_row']})")
    section_data = {}
    
    for row in range(range_info["start_row"], range_info["end_row"] + 1):
        # Column B: label
        label_cell = ws.cell(row=row, column=2)
        label = label_cell.value
        
        if not label:
            continue
        
        # Extract data values for all dates
        values = []
        for col_idx in range(4, 4 + len(dates)):
            cell = ws.cell(row=row, column=col_idx)
            val = cell.value
            if val is not None:
                try:
                    val = float(val)
                    # Round to avoid floating point issues
                    val = round(val, 10)
                except (ValueError, TypeError):
                    pass
            values.append(val)
        
        section_data[str(label).strip()] = {
            "row": row,
            "values": values
        }
    
    baseline["sections"][section_name] = section_data
    print(f"  Extracted {len(section_data)} items")

# Save to JSON
with open(OUTPUT_FILE, "w", encoding="utf-8") as f:
    json.dump(baseline, f, ensure_ascii=False, indent=2)

print(f"\n✅ Baseline data saved to {OUTPUT_FILE}")
print(f"Sections: {list(baseline['sections'].keys())}")
for name, data in baseline["sections"].items():
    print(f"  {name}: {len(data)} items")
