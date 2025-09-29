from io import StringIO
import re
import pandas as pd
import numpy as np

def clean_date(line: str) -> str:
    """Remove commas and extract date in dd/mm/yyyy format."""
    line = line.replace(",", "")
    match = re.search(r"\d{2}/\d{2}/\d{4}", line)
    return match.group(0) if match else line.strip()


def parse_portfolio_csv(contents: str) -> dict:
    """
    Parse multi-portfolio CSV content.
    Returns:
        dict: {portfolio_id: {"metadata": dict, "allocation": list, "categories": dict}}
    """
    portfolios = {}
    lines = [line.strip() for line in contents.splitlines() if line.strip()]
    i = 0
    portfolio_index = 1

    while i < len(lines):
        account_line = re.sub(r"^Account\s*:\s*", "", lines[i+1].replace(",", "").strip())
        # --- Metadata Section
        metadata = {
            "account": account_line,
            "strategy": lines[i+2].replace(",", "").strip(),
            "report_date": clean_date(lines[i+3]),
        }

        i += 4

        # --- Allocation Section
        alloc_lines = []
        i += 1  
        while i < len(lines) and not lines[i].startswith("Security"):
            alloc_lines.append(lines[i])
            i += 1

        csv_text = "\n".join(alloc_lines)
        allocation = pd.read_csv(StringIO(csv_text), header=None)
        allocation = allocation.dropna(axis=1, how="all").reset_index(drop=True)
        if allocation.shape[1] >= 4:
            allocation = allocation.iloc[:, 1:4]
        elif allocation.shape[1] == 3:
            allocation = allocation.iloc[:, 0:3]
        else:
            raise ValueError(f"Unexpected allocation column count: {allocation.shape[1]}")
        allocation.columns = ["Description", "Market Value", "% Assets"]

        allocation = allocation[allocation["Description"].notna()]  # removes row with total value
        allocation = allocation[~allocation["Description"].str.contains("total", case=False, na=False)]
        allocation_categories = allocation["Description"].str.strip().tolist()


        # --- Categories Section
        categories = {}
        cat_index = 0  # track allocation category
        allocation_categories = allocation["Description"].str.strip().tolist()
        allocation_values = allocation["Market Value"].str.replace(",", "").astype(float).tolist()
        
        while i < len(lines) and not lines[i].startswith("CURRENT PORTFOLIO"):
                cat_lines = [lines[i]]
                i += 1
                while i < len(lines) and not lines[i].startswith("CURRENT PORTFOLIO"):
                    if lines[i].strip():
                        cat_lines.append(lines[i])
                    i += 1

                df = pd.read_csv(StringIO("\n".join(cat_lines)))
                df = df.dropna(axis=1, how="all").reset_index(drop=True)

                # Convert cost column to numeric
                total_cost_col = df["Market Value"].str.replace(",", "")
                df["Market Value"] = pd.to_numeric(total_cost_col, errors='coerce').fillna(0)
                
                global_sum = 0
                temp_rows = []
                final_rows = []
                alloc_val = allocation_values[cat_index] if cat_index < len(allocation_values) else None

                curr_sum = 0
                for idx, row in df.iterrows():
                    desc = str(row[df.columns[0]]).strip().lower()
                    cost = row["Market Value"]

                    if "total" in desc:
                        if np.isclose(curr_sum, alloc_val, atol=1):
                            final_rows = temp_rows
                            curr_sum = 0
                            temp_rows = []  
                            category_name = allocation_categories[cat_index].lower() if cat_index < len(allocation_categories) else f"category_{cat_index}"
                            categories[category_name] = pd.DataFrame(final_rows)
                            categories[category_name] = pd.DataFrame(final_rows).dropna(axis=1, how='all')
                            categories[category_name] = pd.DataFrame(final_rows).fillna(0)

                            if cat_index+1 < len(allocation_categories):
                                cat_index += 1
                                alloc_val = allocation_values[cat_index]
                            # alloc_val = allocation_values[cat_index] if cat_index < len(allocation_values) else None
                    else:
                        if cost==0:
                            continue
                        temp_rows.append(row)
                        curr_sum += cost

        portfolios[f"portfolio{portfolio_index}"] = {
            "metadata": metadata,
            "allocation": allocation.to_dict(orient="records"),
            "categories": {k: v.to_dict(orient="records") for k, v in categories.items()},
        }
        
        portfolio_index += 1
    
    return portfolios
     

def prepare_portfolio_storage(parsed_portfolios: dict) -> dict:
    """
    Convert parsed portfolio dict into storage-ready format.
    
    Args:
        parsed_portfolios (dict): Output from parse_portfolio_csv
    
    Returns:
        dict: Storage-ready portfolio structure
    """
    storage_ready = {
        "portfolios": []
    }

    for pid, pdata in parsed_portfolios.items():
        portfolio_entry = {
            "portfolio_id": pid,
            "metadata": pdata.get("metadata", {}),
            "allocation": pdata.get("allocation", []),
            "categories": {}
        }

        for cat_name, df in pdata.get("categories", {}).items():
            portfolio_entry["categories"][cat_name] = df 

        storage_ready["portfolios"].append(portfolio_entry)

    return storage_ready
