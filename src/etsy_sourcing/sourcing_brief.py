from dataclasses import dataclass
@dataclass
class Economics:
    retail_price: float
    platform_fee_rate: float = 0.10
    product_cost: float = 0.0
    intl_transport: float = 0.0
    packaging: float = 0.0
    domestic_shipping: float = 0.0
    damage_allowance_rate: float = 0.03
    @property
    def contribution_margin_dollars(self):
        return self.retail_price*(1-self.platform_fee_rate-self.damage_allowance_rate)-self.product_cost-self.intl_transport-self.packaging-self.domestic_shipping
    @property
    def contribution_margin_pct(self):
        return self.contribution_margin_dollars/self.retail_price if self.retail_price else 0

def decision(opportunity_score: float, margin_pct: float) -> str:
    if margin_pct < .20: return "AVOID"
    if opportunity_score >= 80 and margin_pct >= .40: return "SOURCE"
    if opportunity_score >= 65 and margin_pct >= .30: return "TEST"
    if opportunity_score >= 50: return "WATCH"
    return "AVOID"
