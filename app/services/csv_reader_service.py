import pandas as pd
from io import BytesIO
from fastapi import UploadFile, HTTPException


async def read_tabular_file(file: UploadFile, sheet_name: str = None) -> pd.DataFrame:
    content = await file.read()
    filename = file.filename.lower()

    try:
        if filename.endswith((".xlsx", ".xls", ".xlsm")):
            # 📚 First, check how many sheets exist
            excel_file = pd.ExcelFile(BytesIO(content))
            sheet_names = excel_file.sheet_names
            print(f"📚 Excel file contains {len(sheet_names)} sheet(s): {sheet_names}")
            
            target_sheet = None
            
            # 🎯 If user specified a sheet name, try to find it
            if sheet_name:
                print(f"\n🎯 User requested sheet: '{sheet_name}'")
                # Exact match first
                if sheet_name in sheet_names:
                    target_sheet = sheet_name
                    print(f"  ✅ Found exact match: '{target_sheet}'")
                else:
                    # Try case-insensitive partial match
                    for sn in sheet_names:
                        if sheet_name.lower() in sn.lower() or sn.lower() in sheet_name.lower():
                            target_sheet = sn
                            print(f"  ✅ Found partial match: '{target_sheet}'")
                            break
                    
                    if target_sheet is None:
                        raise HTTPException(
                            status_code=400,
                            detail=f"Sheet '{sheet_name}' not found. Available sheets: {sheet_names}"
                        )
            else:
                # 🔍 Auto-detect: Try to find the sheet with date columns
                print(f"\n🔍 Auto-detecting sheet with date columns...")
                for sn in sheet_names:
                    print(f"\n🔍 Checking sheet: '{sn}'")
                    df_test = pd.read_excel(BytesIO(content), sheet_name=sn, header=None, nrows=5)
                    
                    # Check if any of the first 5 rows contain date-like values
                    has_dates = False
                    for i in range(min(5, len(df_test))):
                        row_values = df_test.iloc[i].astype(str).tolist()
                        # Look for common date patterns
                        date_keywords = ['2025', '2026', 'Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 
                                       'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec', 'W/B', 'Week']
                        if any(keyword in str(val) for val in row_values for keyword in date_keywords):
                            has_dates = True
                            print(f"  ✅ Found date-like values in row {i}: {row_values[:5]}...")
                            break
                    
                    if has_dates:
                        target_sheet = sn
                        print(f"  ✅ Selected sheet '{sn}' as it contains dates")
                        break
                    else:
                        print(f"  ❌ No dates found in first 5 rows")
                
                # If no sheet with dates found, use the first sheet
                if target_sheet is None:
                    target_sheet = sheet_names[0]
                    print(f"\n⚠️ No sheet with dates found, using first sheet: '{target_sheet}'")
            
            # Now read the selected sheet
            df = pd.read_excel(BytesIO(content), sheet_name=target_sheet, header=None)
            print(f"\n📊 Raw Excel data from sheet '{target_sheet}' (first 10 rows):")
            print(df.head(10))
            
            # 🔍 Find the best header row (row with most non-null values)
            header_row = None
            max_non_null = 0
            print("\n🔍 Analyzing potential header rows:")
            for i in range(min(10, len(df))):
                non_null_count = df.iloc[i].notna().sum()
                print(f"  Row {i}: {non_null_count} non-null values - {df.iloc[i].tolist()[:5]}...")
                if non_null_count > max_non_null and non_null_count >= 3:
                    max_non_null = non_null_count
                    header_row = i

            if header_row is None:
                raise HTTPException(
                    status_code=400,
                    detail="Unable to detect header row in Excel file"
                )

            print(f"\n✅ Selected row {header_row} as header (with {max_non_null} non-null values)")

            # ✅ Re-read using detected header
            df = pd.read_excel(
                BytesIO(content),
                sheet_name=target_sheet,
                header=header_row
            )

            # 🧹 Clean column names
            df.columns = (
                df.columns
                .astype(str)
                .str.strip()
                .str.replace(r"^Unnamed:.*", "", regex=True)
            )

            # 🔽 Drop fully empty rows
            df = df.dropna(how="all").reset_index(drop=True)
            
            print(f"\n📋 Final DataFrame shape: {df.shape}")
            print(f"📋 Columns: {df.columns.tolist()}")
            print(f"📋 First few rows after processing:")
            print(df.head())

            return df

        raise HTTPException(
            status_code=400,
            detail="Only Excel files supported here"
        )

    except HTTPException:
        raise

    except Exception as e:
        raise HTTPException(
            status_code=400,
            detail=f"Failed to parse Excel file: {str(e)}"
        )
