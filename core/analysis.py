import pandas as pd
from typing import Dict

def generate_summary(metrics: Dict) -> Dict:
    """Generate a basic portfolio summary"""
    recommendations = []

    if metrics.get("number_of_holdings", 0) < 10:
        recommendations.append("Consider increasing diversification with additional holdings")

    if "concentration_risk" in metrics:
        concentration = metrics["concentration_risk"]
        if isinstance(concentration, dict):
            top_3_pct = concentration.get("top_3_percentage", 0)
            if top_3_pct > 60:
                recommendations.append("High concentration risk - consider rebalancing top holdings")
            elif top_3_pct > 40:
                recommendations.append("Moderate concentration risk - monitor top holdings")

    largest_pct = metrics.get("largest_holding", {}).get("percentage", 0)
    if largest_pct > 20:
        recommendations.append("Single holding exceeds 20% - consider reducing concentration")

    return {
        "type": "summary",
        "metrics": metrics,
        "recommendations": recommendations,
    }

def generate_risk_analysis(df: pd.DataFrame, metrics: Dict) -> Dict:
    """Generate risk-focused analysis"""
    return {
        "type": "risk",
        "concentration_metrics": metrics.get("concentration_risk", {}),
        "diversification_score": min(100, (metrics.get("number_of_holdings", 0) / 20) * 100),
        "risk_level": determine_risk_level(metrics),
        "recommendations": generate_risk_recommendations(metrics),
    }

def generate_allocation_analysis(df: pd.DataFrame, metrics: Dict) -> Dict:
    """Generate allocation-focused analysis"""
    return {
        "type": "allocation",
        "sector_allocation": metrics.get("sector_allocation", {}),
        "holding_distribution": metrics.get("largest_holding", {}),
        "diversification_assessment": assess_diversification(metrics),
        "recommendations": generate_allocation_recommendations(metrics),
    }

def determine_risk_level(metrics: Dict) -> str:
    """Determine overall portfolio risk level"""
    risk_score = 0

    if "concentration_risk" in metrics:
        top_3_pct = metrics["concentration_risk"].get("top_3_percentage", 0)
        if top_3_pct > 60:
            risk_score += 3
        elif top_3_pct > 40:
            risk_score += 2
        elif top_3_pct > 25:
            risk_score += 1

    num_holdings = metrics.get("number_of_holdings", 0)
    if num_holdings < 5:
        risk_score += 3
    elif num_holdings < 10:
        risk_score += 2
    elif num_holdings < 15:
        risk_score += 1

    if risk_score >= 4:
        return "High"
    elif risk_score >= 2:
        return "Moderate"
    else:
        return "Low"

def assess_diversification(metrics: Dict) -> str:
    """Assess portfolio diversification"""
    num_holdings = metrics.get("number_of_holdings", 0)
    if num_holdings >= 20:
        return "Well diversified"
    elif num_holdings >= 10:
        return "Moderately diversified"
    elif num_holdings >= 5:
        return "Limited diversification"
    else:
        return "Poor diversification"

def generate_risk_recommendations(metrics: Dict) -> list:
    """Generate risk-specific recommendations"""
    recommendations = []
    num_holdings = metrics.get("number_of_holdings", 0)

    if num_holdings < 15:
        recommendations.append(
            f"Increase diversification - current {num_holdings} holdings may not provide adequate risk reduction"
        )

    if "concentration_risk" in metrics:
        hhi = metrics["concentration_risk"].get("herfindahl_index", 0)
        if hhi > 0.2:
            recommendations.append("High concentration detected - consider rebalancing to reduce single-stock risk")

    return recommendations

def generate_allocation_recommendations(metrics: Dict) -> list:
    """Generate allocation-specific recommendations"""
    recommendations = []
    if "sector_allocation" in metrics:
        sector_data = metrics["sector_allocation"]
        max_sector_pct = max(sector_data.values()) if sector_data else 0

        if max_sector_pct > 40:
            recommendations.append("Consider reducing exposure to dominant sector")
        if len(sector_data) < 5:
            recommendations.append("Consider adding exposure to additional sectors")

    return recommendations
