from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
import pandas as pd
import logging
from core import storage  

logger = logging.getLogger(__name__)
router = APIRouter()

class QueryRequest(BaseModel):
    question: str

# Placeholders for AI integration
def create_portfolio_context(df_alloc, df_holdings, metrics, question):
    print(metrics)
    """
    Build a consolidated portfolio context for LLM analysis.
    """

    context_parts = [
        "=== Consolidated Portfolio Overview ===",
        f"Number of portfolios: {metrics.get('num_portfolios', 0)}",
        f"Total Market Value: {metrics.get('total_market_value', 0):,.2f}",
    ]

    # Allocation summary
    if "allocations_summary" in metrics:
        context_parts.append("\n--- Allocation Breakdown ---")
        for desc, val in metrics["allocations_summary"].items():
            context_parts.append(f"{desc}: {val:,.2f}")

    # Top securities
    if "top_securities" in metrics:
        context_parts.append("\n--- Top Securities ---")
        for sec, val in metrics["top_securities"].items():
            context_parts.append(f"{sec}: {val:,.2f}")

    # Additional metrics
    context_parts.append("\n--- Portfolio Performance Metrics ---")
    if "total_return" in metrics:
        context_parts.append(f"Average Total Return: {metrics['total_return']*100:.2f}%")
    if "price_appreciation" in metrics:
        context_parts.append(f"Average Price Appreciation: {metrics['price_appreciation']:.2f}")
    if "dividend_yield" in metrics:
        context_parts.append(f"Average Dividend Yield: {metrics['dividend_yield']*100:.2f}%")
    if "cash_flow_yield" in metrics:
        context_parts.append(f"Cash Flow Yield: {metrics['cash_flow_yield']*100:.2f}%")
    if "asset_allocation" in metrics:
        context_parts.append("\n--- Asset Allocation ---")
        for sec, val in metrics["asset_allocation"].items():
            context_parts.append(f"{sec}: {val*100:.2f}%")
    if "concentration_risk" in metrics:
        context_parts.append(f"\nConcentration Risk (max weight): {metrics['concentration_risk']*100:.2f}%")
    if "hhi" in metrics:
        context_parts.append(f"Herfindahl-Hirschman Index (HHI): {metrics['hhi']:.4f}")

    # User question
    context_parts.append("\n=== User Question ===")
    context_parts.append(question)

    print(context_parts)
    
    return "\n".join(context_parts)
    return {"alloc": df_alloc, "holdings": df_holdings, "metrics": metrics, "question": question}

def generate_portfolio_analysis(context, metrics, question):
    return {
        "summary": "This is a sample portfolio analysis summary.",
        "metrics": metrics, 
        "pie chart data": {"labels": ["Equity", "Debt"], "values": [70, 30]}
    }


@router.post("/query")
async def query_portfolio(request: QueryRequest):
    try:
        if not storage.portfolio_storage:
            raise HTTPException(status_code=400, detail="No portfolio uploaded yet.")

        all_holdings_list = []
        df_alloc = pd.DataFrame()

        for pdata in storage.portfolio_storage.get("portfolios", []):
            pid = pdata.get("portfolio_id")
            
            # Process categories
            categories = pdata.get("categories", {})
            for category, holdings in categories.items():
                for h in holdings:
                    row_with_id = {"portfolio_id": pid, "category": category, **h}
                    all_holdings_list.append(row_with_id)
            
            # Process allocation and add portfolio_id
            if "allocation" in pdata:
                alloc_df = pd.DataFrame(pdata["allocation"])
                alloc_df["portfolio_id"] = pid  # add portfolio id
                df_alloc = pd.concat([df_alloc, alloc_df], ignore_index=True)

        # Convert holdings list to DataFrame once
        df_holdings = pd.DataFrame(all_holdings_list)

        print("df_alloc", df_alloc)
        print(df_holdings)

        # Calculate metrics 
        metrics = {}
        if not df_alloc.empty and "Market Value" in df_alloc.columns:
            df_alloc["Market Value"] = pd.to_numeric(df_alloc["Market Value"].replace({",": ""}, regex=True), errors="coerce")
            metrics["allocations_summary"] = df_alloc.groupby("Description")["Market Value"].sum().sort_values(ascending=False).to_dict()
            metrics["num_portfolios"] = len(storage.portfolio_storage.get("portfolios", []))

        if not df_holdings.empty:
            for col in ["Total Cost", "Market Value", "Income", "Quantity", "Unit Cost", "Market Price"]:
                if col in df_holdings.columns:
                    df_holdings[col] = pd.to_numeric(df_holdings[col].replace({",": ""}, regex=True), errors="coerce")

            if all(c in df_holdings.columns for c in ["Market Value", "Total Cost", "Income"]):
                df_holdings["Total Return"] = ((df_holdings["Market Value"] + df_holdings["Income"] - df_holdings["Total Cost"]) / df_holdings["Total Cost"])
                metrics["total_return"] = df_holdings["Total Return"].mean()

            if all(c in df_holdings.columns for c in ["Market Price", "Unit Cost"]):
                df_holdings["Price Appreciation"] = df_holdings["Market Price"] - df_holdings["Unit Cost"]
                metrics["price_appreciation"] = df_holdings["Price Appreciation"].mean()

            if all(c in df_holdings.columns for c in ["Income", "Market Value"]):
                df_holdings["Dividend Yield"] = df_holdings["Income"] / df_holdings["Market Value"]
                metrics["dividend_yield"] = df_holdings["Dividend Yield"].mean()
                metrics["cash_flow_yield"] = df_holdings["Income"].sum() / df_holdings["Market Value"].sum()

            if "Market Value" in df_holdings.columns:
                df_holdings["Market Value"] = pd.to_numeric(
                    df_holdings["Market Value"].astype(str).str.replace(",", ""), errors="coerce"
                )
                metrics["total_market_value"] = df_holdings["Market Value"].sum()


            if "Market Value" in df_holdings.columns:
                total_mv = df_holdings["Market Value"].sum()
                if total_mv > 0:
                    df_holdings["Weight"] = df_holdings["Market Value"] / total_mv
                    metrics["asset_allocation"] = df_holdings.groupby("Security")["Weight"].sum().sort_values(ascending=False).to_dict()
                    metrics["concentration_risk"] = df_holdings["Weight"].max()
                    metrics["hhi"] = (df_holdings["Weight"] ** 2).sum()

            metrics["top_securities"] = (
                df_holdings.groupby("Security")["Market Value"]
                            .sum()
                            .sort_values(ascending=False)
                            .head(10)
                            .to_dict()
            )

        context = create_portfolio_context(df_alloc, df_holdings, metrics, request.question)
        answer = generate_portfolio_analysis(context, metrics, request.question)

        # At the end of query_portfolio()
        charts = {
            "top_holdings": answer.get("pie chart data", {"labels": [], "values": []}),
            "sector_allocation": {"labels": [], "values": []},  # placeholder
            "performance_vs_index": {
                "labels": [],
                "portfolio_values": [],
                "index_values": []
            }
        }

        return {
            "status": "success",
            "question": request.question,
            "answer": answer,
            "metrics": answer.get("metrics", {}),
            "summary": answer.get("summary", "No summary available."),
            "raw_metrics": metrics,
            "charts": charts
        }


    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error processing query: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error processing query: {str(e)}")
