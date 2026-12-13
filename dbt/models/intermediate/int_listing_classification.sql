with base as (
    select
        *,
        lower(concat(
            coalesce(title, ''), ' ',
            coalesce(description, ''), ' ',
            coalesce(to_json_string(tags_json), ''), ' ',
            coalesce(to_json_string(materials_json), '')
        )) as text_blob
    from {{ ref('stg_etsy_listings') }}
)

select
    *,
    case
        when regexp_contains(text_blob, r'\b(candle|soy wax|beeswax|wick)\b') then 'candle'
        when regexp_contains(text_blob, r'\b(tote bags?|shopper bags?|market bags?)\b') then 'textile_accessory'
        when regexp_contains(text_blob, r'\b(table runners?|table linens?|textile)\b') then 'textile'
        when regexp_contains(text_blob, r'\b(ceramic|pottery|talavera|stoneware|earthenware|clay)\b') then 'ceramic_tabletop'
        else 'other'
    end as product_family,
    case
        when regexp_contains(text_blob, r'\b(ceramic|pottery|talavera|stoneware|earthenware|clay)\b')
             and regexp_contains(text_blob, r'\b(candle|soy wax|beeswax|wick)\b') then 'container_candle'
        when regexp_contains(text_blob, r'\b(tote bags?|shopper bags?|market bags?)\b') then 'tote_bag'
        when regexp_contains(text_blob, r'\btable runners?\b') then 'table_runner'
        when regexp_contains(text_blob, r'\bspoon rests?\b') then 'spoon_rest'
        when regexp_contains(text_blob, r'\b(serving trays?|ceramic trays?|platters?)\b') then 'serving_tray'
        when regexp_contains(text_blob, r'\b(dinnerware|tableware|dishware)( sets?)?\b') then 'dinnerware_set'
        when regexp_contains(text_blob, r'\b(coffee|tea) (sets?|services?)\b') then 'drinkware_set'
        when regexp_contains(text_blob, r'\b(jewelry|jewellery|trinket) boxes?\b') then 'jewelry_box'
        when regexp_contains(text_blob, r'\bplates?|saucers?\b') then 'plate'
        when regexp_contains(text_blob, r'\bplanters?\b') then 'planter'
        when regexp_contains(text_blob, r'\b(vases?|vessels?)\b') then 'vase'
        when regexp_contains(text_blob, r'\bmugs?\b') then 'mug'
        when regexp_contains(text_blob, r'\bcups?\b') then 'cup'
        when regexp_contains(text_blob, r'\bbowls?\b') then 'bowl'
        when regexp_contains(text_blob, r'\bcandles?\b') then 'candle'
        else 'other'
    end as product_type,
    case
        when regexp_contains(text_blob, r'\b(made in mexico|mexican made|hecho en m[eé]xico|from mexico)\b') then 'mexico'
        when regexp_contains(text_blob, r'\b(mexican|mexico|talavera|oaxaca|oaxacan|puebla|guanajuato|tonal[aá])\b') then 'mexico_positioned'
        when regexp_contains(text_blob, r'\bportuguese|portugal\b') then 'portugal_positioned'
        when regexp_contains(text_blob, r'\bmoroccan|morocco\b') then 'morocco_positioned'
        when regexp_contains(text_blob, r'\bitalian|italy\b') then 'italy_positioned'
        else 'unknown'
    end as origin,
    case
        when regexp_contains(text_blob, r'\boaxaca|oaxacan\b') then 'oaxaca'
        when regexp_contains(text_blob, r'\bpuebla\b') then 'puebla'
        when regexp_contains(text_blob, r'\bguanajuato\b') then 'guanajuato'
        when regexp_contains(text_blob, r'\btonal[aá]\b') then 'tonala'
        else 'unknown'
    end as region,
    case
        when regexp_contains(text_blob, r'\btalavera\b') then 'talavera'
        when regexp_contains(text_blob, r'\bmodern|contemporary\b') then 'modern'
        when regexp_contains(text_blob, r'\bminimal(ist)?\b') then 'minimal'
        when regexp_contains(text_blob, r'\bboho|bohemian\b') then 'boho'
        when regexp_contains(text_blob, r'\bsouthwestern\b') then 'southwestern'
        when regexp_contains(text_blob, r'\brustic\b') then 'rustic'
        else 'unspecified'
    end as style,
    case
        when regexp_contains(text_blob, r'\bgeometric\b') then 'geometric'
        when regexp_contains(text_blob, r'\bfloral|flower\b') then 'floral'
        when regexp_contains(text_blob, r'\b(striped?|stripes?)\b') then 'striped'
        when regexp_contains(text_blob, r'\baztec\b') then 'aztec'
        else 'unspecified'
    end as pattern,
    case
        when regexp_contains(text_blob, r'\bcotton\b') then 'cotton'
        when regexp_contains(text_blob, r'\blinen\b') then 'linen'
        when regexp_contains(text_blob, r'\bjute\b') then 'jute'
        when regexp_contains(text_blob, r'\bwool\b') then 'wool'
        when regexp_contains(text_blob, r'\bpolyester\b') then 'polyester'
        when regexp_contains(text_blob, r'\b(stoneware|earthenware|ceramic|pottery|clay)\b') then 'ceramic'
        else 'unknown'
    end as material,
    case
        when regexp_contains(text_blob, r'\b(handwoven|hand woven|handloom|hand loom)\b') then 'handwoven'
        when regexp_contains(text_blob, r'\bwoven\b') then 'woven'
        when regexp_contains(text_blob, r'\bembroider(ed|y)?\b') then 'embroidered'
        else 'unknown'
    end as construction,
    case
        when regexp_contains(text_blob, r'\bblack\b') and regexp_contains(text_blob, r'\bwhite|cream|ivory\b') then 'black_white'
        when regexp_contains(text_blob, r'\bblue\b') and regexp_contains(text_blob, r'\bwhite\b') then 'blue_white'
        when regexp_contains(text_blob, r'\bneutral|beige|cream|ivory|natural\b') then 'neutral'
        when regexp_contains(text_blob, r'\bterracotta|terra cotta|rust\b') then 'terracotta'
        when regexp_contains(text_blob, r'\bearth tone|earth-tone\b') then 'earth_tone'
        when regexp_contains(text_blob, r'\bmulticolor(ed)?|colorful\b') then 'multicolor'
        else 'other_or_unknown'
    end as color_family,
    case
        when regexp_contains(text_blob, r'\bhand[ -]?painted\b') then 'hand_painted'
        when regexp_contains(text_blob, r'\bhand[ -]?woven|handloom\b') then 'handwoven'
        when regexp_contains(text_blob, r'\bhandmade|hand made|artisan|artisanal\b') then 'handmade_or_artisan'
        else 'unknown'
    end as production_method,
    case
        when regexp_contains(text_blob, r'\btable runner|table linen\b') then 'tabletop_decor'
        when regexp_contains(text_blob, r'\bcandle\b') then 'home_fragrance'
        when regexp_contains(text_blob, r'\bplanter\b') then 'plant_display'
        when regexp_contains(text_blob, r'\bserve|serving|platter|bowl|mug|cup\b') then 'serveware'
        else 'home_decor'
    end as use_case,
    case
        when regexp_contains(text_blob, r'\bhousewarming\b') then 'housewarming'
        when regexp_contains(text_blob, r'\bhostess\b') then 'hostess_gift'
        when regexp_contains(text_blob, r'\bwedding\b') then 'wedding'
        when regexp_contains(text_blob, r"\bmother'?s day\b") then 'mothers_day'
        when regexp_contains(text_blob, r'\bgift\b') then 'general_gifting'
        else 'unspecified'
    end as occasion,
    case
        when regexp_contains(text_blob, r'\b(reusable|refillable)\b')
             and regexp_contains(text_blob, r'\b(ceramic|pottery|stoneware|clay)\b') then 'reusable_ceramic'
        when regexp_contains(text_blob, r'\b(ceramic|pottery|stoneware|clay)\b')
             and regexp_contains(text_blob, r'\bcandle\b') then 'ceramic'
        else 'not_applicable_or_unknown'
    end as vessel_type,
    regexp_contains(text_blob, r'\b(handmade|hand made|hand-painted|hand painted|handwoven|hand woven|artisan|artisanal)\b') as handmade_signal,
    regexp_contains(text_blob, r'\b(made in mexico|mexican made|hecho en m[eé]xico|made in puebla|made in oaxaca|made in guanajuato)\b') as made_in_mexico_signal
from base
