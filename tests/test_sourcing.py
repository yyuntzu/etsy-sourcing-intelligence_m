from src.etsy_sourcing.sourcing_brief import Economics, decision
from src.etsy_sourcing.collector import infer_product_family

def test_economics():
    e=Economics(retail_price=60,product_cost=15,intl_transport=4,packaging=2,domestic_shipping=8)
    assert e.contribution_margin_dollars > 20
    assert decision(85,e.contribution_margin_pct) in {'SOURCE','TEST'}


def test_product_family_uses_explicit_value_first():
    query = {"query_id": "runner_modern", "product_family": "custom_family"}
    assert infer_product_family(query) == "custom_family"


def test_product_family_uses_configured_prefix():
    query = {"query_id": "candle_ceramic"}
    config = {"taxonomy": {"query_prefix_product_family": {"candle_": "candle_vessel"}}}
    assert infer_product_family(query, config) == "candle_vessel"


def test_product_family_has_backward_compatible_fallback():
    assert infer_product_family({"query_id": "tote_handwoven_mexican"}) == "textile_accessory"
    assert infer_product_family({"query_id": "runner_generic"}) == "table_runner"
    assert infer_product_family({"query_id": "candle_ceramic"}) == "candle"
    assert infer_product_family({"query_id": "talavera_bowl"}) == "ceramic_tabletop"
