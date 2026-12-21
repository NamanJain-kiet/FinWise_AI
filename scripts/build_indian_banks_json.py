"""Build data/indian_banks.json from RBI-aligned lists. Run: python scripts/build_indian_banks_json.py"""
from __future__ import annotations

import json
from pathlib import Path
from urllib.parse import quote

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "data" / "indian_banks.json"

# Wikimedia Commons SVGs (educational use); key matches bank code where possible.
WM = {
    "SBI": "https://upload.wikimedia.org/wikipedia/commons/8/81/State_Bank_of_India_Logo.svg",
    "BOB": "https://upload.wikimedia.org/wikipedia/en/b/b5/Bank_of_Baroda_Logo.svg",
    "BOI": "https://upload.wikimedia.org/wikipedia/commons/5/55/Bank_of_India_logo.svg",
    "BOM": "https://upload.wikimedia.org/wikipedia/commons/e/e8/Bank_of_Maharashtra_Logo.svg",
    "CANARA": "https://upload.wikimedia.org/wikipedia/commons/8/8e/Canara_Bank_Logo.svg",
    "CBI": "https://upload.wikimedia.org/wikipedia/commons/0/0b/Central_Bank_of_India_Logo.svg",
    "INDIANB": "https://upload.wikimedia.org/wikipedia/commons/4/4d/Indian_Bank_logo.svg",
    "IOB": "https://upload.wikimedia.org/wikipedia/commons/9/9d/Indian_Overseas_Bank_logo.svg",
    "PNB": "https://upload.wikimedia.org/wikipedia/commons/9/9e/Punjab_National_Bank_Logo.svg",
    "UCO": "https://upload.wikimedia.org/wikipedia/commons/8/8c/UCO_Bank_Logo.svg",
    "UNION": "https://upload.wikimedia.org/wikipedia/commons/7/7b/Union_Bank_of_India_Logo.svg",
    # Paths verified via Commons / enwiki APIs (older Commons paths often 404).
    "AXIS": "https://upload.wikimedia.org/wikipedia/commons/1/1a/Axis_Bank_logo.svg",
    "BANDHAN": "https://upload.wikimedia.org/wikipedia/commons/a/a0/Bandhan_Bank_Svg_Logo.svg",
    "FEDERAL": "https://upload.wikimedia.org/wikipedia/commons/d/d0/Federal_bank_India.svg",
    "HDFC": "https://upload.wikimedia.org/wikipedia/commons/2/2d/HDFC_Bank_Logo.svg",
    "ICICI": "https://upload.wikimedia.org/wikipedia/commons/1/1d/ICICI_Bank_Logo.svg",
    "INDUS": "https://upload.wikimedia.org/wikipedia/commons/5/5a/IndusInd_Bank_Logo.svg",
    "IDFCFIRST": "https://upload.wikimedia.org/wikipedia/commons/c/c5/IDFC_First_Bank_Logo.svg",
    "JKB": "https://upload.wikimedia.org/wikipedia/en/1/12/Jammu_%26_Kashmir_Bank_Logo.svg",
    "KOTAK": "https://upload.wikimedia.org/wikipedia/commons/3/30/Kotak_Mahindra_Group_logo.svg",
    "RBL": "https://upload.wikimedia.org/wikipedia/en/8/8d/RBL_Bank_Logo.svg",
    "SIB": "https://upload.wikimedia.org/wikipedia/en/8/81/South_Indian_Bank_logo.svg",
    "YESB": "https://upload.wikimedia.org/wikipedia/commons/5/5a/YES_Bank_logo.svg",
    "IDBI": "https://upload.wikimedia.org/wikipedia/en/4/41/IDBI_Logo.svg",
    "CSB": "https://upload.wikimedia.org/wikipedia/commons/9/9f/CSB_Bank_New_Logo-02.svg",
    "CUB": "https://upload.wikimedia.org/wikipedia/en/2/21/City_Union_Bank.svg",
    "DCB": "https://upload.wikimedia.org/wikipedia/commons/1/19/Development_Credit_Bank.svg",
    "KVB": "https://upload.wikimedia.org/wikipedia/commons/9/92/Karur_Vysya_Bank.svg",
    "DBS": "https://upload.wikimedia.org/wikipedia/commons/4/4e/DBS_Bank_Logo.svg",
    "HSBC": "https://upload.wikimedia.org/wikipedia/commons/c/c2/HSBC_logo.svg",
    "STANCHART": "https://upload.wikimedia.org/wikipedia/commons/9/9b/Standard_Chartered_logo.svg",
    "CITI": "https://upload.wikimedia.org/wikipedia/commons/1/1b/Citi.svg",
    "DEUTSCHE": "https://upload.wikimedia.org/wikipedia/commons/7/7b/Deutsche_Bank_logo_without_wordmark.svg",
    "BNPP": "https://upload.wikimedia.org/wikipedia/commons/0/04/BNP_Paribas.svg",
    "BARCLAYS": "https://upload.wikimedia.org/wikipedia/commons/1/1d/Barclays_logo.svg",
    "AIRTELPB": "https://upload.wikimedia.org/wikipedia/commons/9/9a/Airtel_logo.svg",
    "PAYTMPB": "https://upload.wikimedia.org/wikipedia/commons/2/24/Paytm_logo.svg",
}

# Official / primary websites — used for favicons when no Wikimedia logo or as img fallback.
DOMAIN_BY_CODE: dict[str, str] = {
    "SBI": "sbi.co.in",
    "BOB": "bankofbaroda.in",
    "BOI": "bankofindia.co.in",
    "BOM": "bankofmaharashtra.in",
    "CANARA": "canarabank.com",
    "CBI": "centralbankofindia.co.in",
    "INDIANB": "indianbank.in",
    "IOB": "iob.in",
    "PNB": "pnbindia.in",
    "PSB": "psbindia.co.in",
    "UCO": "ucobank.com",
    "UNION": "unionbankofindia.co.in",
    "AXIS": "axisbank.com",
    "BANDHAN": "bandhanbank.com",
    "CSB": "csbbank.com",
    "CUB": "cityunionbank.in",
    "DCB": "dcbbank.com",
    "DHANLAX": "dhanbank.com",
    "FEDERAL": "federalbank.co.in",
    "HDFC": "hdfcbank.com",
    "ICICI": "icicibank.com",
    "INDUS": "indusind.com",
    "IDFCFIRST": "idfcfirstbank.com",
    "JKB": "jkbank.com",
    "KARNATAKA": "karnatakabank.com",
    "KVB": "kvb.co.in",
    "KOTAK": "kotak.com",
    "NAINITAL": "nainitalbank.co.in",
    "RBL": "rblbank.com",
    "SIB": "southindianbank.com",
    "TMB": "tmb.in",
    "YESB": "yesbank.in",
    "IDBI": "idbibank.in",
    "COASTAL": "coastalareabank.in",
    "KBSLAB": "kbsbank.in",
    "AUSFB": "aubank.in",
    "CAPSFB": "bankcasf.com",
    "EQUITAS": "equitasbank.com",
    "ESAF": "esafbank.com",
    "SURYODAY": "suryodaybank.com",
    "SLICESFB": "sliceit.com",
    "UJJIVAN": "ujjivansfb.in",
    "UTKARSH": "utkarsh.bank",
    "JANA": "janabank.com",
    "SHIVALIK": "shivalikbank.com",
    "UNITY": "unitybank.co.in",
    "AIRTELPB": "airtel.in",
    "IPPB": "ippbonline.com",
    "FINOPB": "finobank.com",
    "PAYTMPB": "paytmpaymentsbank.com",
    "JIOPB": "jiobank.com",
    "NSDLPB": "nsdlbank.in",
    "RRB_APGB": "andhrapragathigrameenabank.in",
    "RRB_AGVB": "assamgraminbank.org",
    "RRB_APRB": "aprb.in",
    "RRB_BGB": "bihargraminbank.in",
    "RRB_CGGB": "chhattisgarhgraminbank.com",
    "RRB_GGB": "gujaratgraminbank.com",
    "RRB_HRGB": "haryanagraminbank.org",
    "RRB_HPGB": "himachalpradeshgraminbank.org",
    "RRB_JRGB": "jharkhandgraminbank.in",
    "RRB_JKGB": "jkgrameenbank.in",
    "RRB_KTKGB": "karnatakagraminbank.com",
    "RRB_KGB": "keralagrameenbank.org",
    "RRB_MHGB": "mahagramin.in",
    "RRB_MPGB": "mpgb.co.in",
    "RRB_MNRB": "manipurruralbank.com",
    "RRB_MGRB": "meghalayaruralbank.com",
    "RRB_MIZRB": "mizoramruralbank.in",
    "RRB_NLARB": "nagalandruralbank.com",
    "RRB_ODGB": "odishabank.in",
    "RRB_PNGB": "punjabgraminbank.org",
    "RRB_PYGB": "pygb.bank.in",
    "RRB_RJGB": "rajasthangraminbank.com",
    "RRB_TNGB": "tamilnadagramabank.com",
    "RRB_TSGB": "telanganabank.in",
    "RRB_TRGB": "tripuragraminbank.in",
    "RRB_UPGB": "upgb.in",
    "RRB_UKGB": "uttarakhandgraminbank.com",
    "RRB_WBGB": "bangiyagrameenbank.in",
    "ABBANK": "abbl.com",
    "AMEX": "americanexpress.com",
    "ANZ": "anz.com",
    "BARCLAYS": "barclays.co.uk",
    "BOFA": "bankofamerica.com",
    "BBK": "bbkonline.com",
    "BOCEYLON": "bankofceylon.lk",
    "BOCHINA": "bankofchina.com",
    "SCOTIA": "scotiabank.com",
    "BNPP": "bnpparibas.com",
    "CITI": "citi.com",
    "RABO": "rabobank.com",
    "CREDAG": "credit-agricole.com",
    "CTBC": "ctbcbank.com",
    "DBS": "dbs.com",
    "DEUTSCHE": "db.com",
    "DOHA": "dohabank.qa",
    "ENBD": "emiratesnbd.com",
    "FAB": "bankfab.com",
    "FIRSTRAND": "firstrand.co.za",
    "HSBC": "hsbc.co.in",
    "ICBC": "icbc.com.cn",
    "IBK": "ibk.co.kr",
    "JPM": "jpmorganchase.com",
    "VTB": "vtb.com",
    "HANA": "hanabank.com",
    "KOOKMIN": "kbstar.com",
    "MASHREQ": "mashreqbank.com",
    "MIZUHO": "mizuhogroup.com",
    "MUFG": "bk.mufg.jp",
    "NONGHYUP": "nhbank.com",
    "NATWEST": "natwest.com",
    "MAYBANK": "maybank2u.com.my",
    "QNB": "qnb.com",
    "SBER": "sberbank.ru",
    "SBM": "sbmbank.co.in",
    "SHINHAN": "shinhanglobal.com",
    "SOCGEN": "societegenerale.com",
    "SONALI": "sonalibank.com.bd",
    "STANCHART": "sc.com",
    "SMBC": "smbcgroup.com",
    "UBS": "ubs.com",
    "UOB": "uobgroup.com",
    "WOORI": "wooribank.com",
}


def _favicon(domain: str) -> str:
    """High-res raster fallback via Google (crisp at ~72px UI tiles)."""
    if not domain:
        return ""
    root = domain.strip().lower().rstrip("/")
    site = root if root.startswith("http") else f"https://{root}"
    return (
        "https://t3.gstatic.com/faviconV2?client=SOCIAL&type=FAVICON"
        "&fallback_opts=TYPE,SIZE,URL&url="
        + quote(site, safe="")
        + "&size=256"
    )


def b(code: str, label: str, category: str, color: str, logo: str | None = None) -> dict:
    wm = logo if logo is not None else WM.get(code)
    dom = DOMAIN_BY_CODE.get(code)
    fav = _favicon(dom) if dom else None
    if wm:
        primary = wm
        backup = fav if (fav and fav != wm) else None
    else:
        primary = fav
        backup = None
    return {
        "code": code,
        "label": label,
        "category": category,
        "color": color,
        "logo": primary,
        "logo_backup": backup,
    }


def main() -> None:
    banks: list[dict] = []

    # Public Sector (12)
    banks += [
        b("SBI", "State Bank of India", "Public Sector Bank", "#224B96"),
        b("BOB", "Bank of Baroda", "Public Sector Bank", "#F48120"),
        b("BOI", "Bank of India", "Public Sector Bank", "#E85D04"),
        b("BOM", "Bank of Maharashtra", "Public Sector Bank", "#00529C"),
        b("CANARA", "Canara Bank", "Public Sector Bank", "#00A651"),
        b("CBI", "Central Bank of India", "Public Sector Bank", "#004C97"),
        b("INDIANB", "Indian Bank", "Public Sector Bank", "#004B8D"),
        b("IOB", "Indian Overseas Bank", "Public Sector Bank", "#1E4694"),
        b("PNB", "Punjab National Bank", "Public Sector Bank", "#0B4F9C"),
        b("PSB", "Punjab & Sind Bank", "Public Sector Bank", "#0F4C81", None),
        b("UCO", "UCO Bank", "Public Sector Bank", "#004990"),
        b("UNION", "Union Bank of India", "Public Sector Bank", "#FF6600"),
    ]

    # Private Sector (RBI Bank Links)
    banks += [
        b("AXIS", "Axis Bank Ltd.", "Private Sector Bank", "#800080"),
        b("BANDHAN", "Bandhan Bank Ltd.", "Private Sector Bank", "#5C2D91"),
        b("CSB", "CSB Bank Limited", "Private Sector Bank", "#0E3A59", None),
        b("CUB", "City Union Bank Ltd.", "Private Sector Bank", "#C41E3A", None),
        b("DCB", "DCB Bank Ltd.", "Private Sector Bank", "#003D7A", None),
        b("DHANLAX", "Dhanlaxmi Bank Ltd.", "Private Sector Bank", "#8B1538", None),
        b("FEDERAL", "Federal Bank Ltd.", "Private Sector Bank", "#004E98"),
        b("HDFC", "HDFC Bank Ltd.", "Private Sector Bank", "#004C8F"),
        b("ICICI", "ICICI Bank Ltd.", "Private Sector Bank", "#F37A20"),
        b("INDUS", "IndusInd Bank Ltd.", "Private Sector Bank", "#ED1C24"),
        b("IDFCFIRST", "IDFC FIRST Bank Limited", "Private Sector Bank", "#73246C"),
        b("JKB", "Jammu & Kashmir Bank Ltd.", "Private Sector Bank", "#006B3F"),
        b("KARNATAKA", "Karnataka Bank Ltd.", "Private Sector Bank", "#B8860B", None),
        b("KVB", "Karur Vysya Bank Ltd.", "Private Sector Bank", "#003B7A", None),
        b("KOTAK", "Kotak Mahindra Bank Ltd.", "Private Sector Bank", "#EC1C24"),
        b("NAINITAL", "Nainital Bank Ltd.", "Private Sector Bank", "#1B5E20", None),
        b("RBL", "RBL Bank Ltd.", "Private Sector Bank", "#003978"),
        b("SIB", "South Indian Bank Ltd.", "Private Sector Bank", "#003DA5"),
        b("TMB", "Tamilnad Mercantile Bank Ltd.", "Private Sector Bank", "#B71C1C", None),
        b("YESB", "YES Bank Ltd.", "Private Sector Bank", "#00418D"),
        b("IDBI", "IDBI Bank Limited", "Private Sector Bank", "#007F3D"),
    ]

    # Local Area Banks
    banks += [
        b("COASTAL", "Coastal Local Area Bank Ltd", "Local Area Bank", "#0277BD", None),
        b("KBSLAB", "Krishna Bhima Samruddhi LAB Ltd", "Local Area Bank", "#6A1B9A", None),
    ]

    # Small Finance Banks
    banks += [
        b("AUSFB", "AU Small Finance Bank Ltd.", "Small Finance Bank", "#C62828", None),
        b("CAPSFB", "Capital Small Finance Bank Ltd", "Small Finance Bank", "#1565C0", None),
        b("EQUITAS", "Equitas Small Finance Bank Ltd", "Small Finance Bank", "#00838F", None),
        b("ESAF", "ESAF Small Finance Bank Ltd.", "Small Finance Bank", "#2E7D32", None),
        b("SURYODAY", "Suryoday Small Finance Bank Ltd.", "Small Finance Bank", "#C2185B", None),
        b("SLICESFB", "Slice Small Finance Bank Ltd.", "Small Finance Bank", "#6A1B9A", None),
        b("UJJIVAN", "Ujjivan Small Finance Bank Ltd.", "Small Finance Bank", "#E65100", None),
        b("UTKARSH", "Utkarsh Small Finance Bank Ltd.", "Small Finance Bank", "#4527A0", None),
        b("JANA", "Jana Small Finance Bank Ltd", "Small Finance Bank", "#283593", None),
        b("SHIVALIK", "Shivalik Small Finance Bank Ltd.", "Small Finance Bank", "#37474F", None),
        b("UNITY", "Unity Small Finance Bank Ltd.", "Small Finance Bank", "#00695C", None),
    ]

    # Payment Banks
    banks += [
        b("AIRTELPB", "Airtel Payments Bank Ltd", "Payments Bank", "#E60012"),
        b("IPPB", "India Post Payments Bank Ltd", "Payments Bank", "#D84315", None),
        b("FINOPB", "FINO Payments Bank Ltd", "Payments Bank", "#1565C0", None),
        b("PAYTMPB", "Paytm Payments Bank Ltd", "Payments Bank", "#00BAF2"),
        b("JIOPB", "Jio Payments Bank Ltd", "Payments Bank", "#0A2885", None),
        b("NSDLPB", "NSDL Payments Bank Limited", "Payments Bank", "#1A237E", None),
    ]

    # Regional Rural Banks (28 — RBI Bank Links)
    rrb = [
        ("RRB_APGB", "Andhra Pradesh Grameena Bank", "#0D47A1"),
        ("RRB_AGVB", "Assam Gramin Bank", "#33691E"),
        ("RRB_APRB", "Arunachal Pradesh Rural Bank", "#455A64"),
        ("RRB_BGB", "Bihar Gramin Bank", "#B71C1C"),
        ("RRB_CGGB", "Chhattisgarh Gramin Bank", "#FF6F00"),
        ("RRB_GGB", "Gujarat Gramin Bank", "#283593"),
        ("RRB_HRGB", "Haryana Gramin Bank", "#558B2E"),
        ("RRB_HPGB", "Himachal Pradesh Gramin Bank", "#0277BD"),
        ("RRB_JRGB", "Jharkhand Gramin Bank", "#6A1B9A"),
        ("RRB_JKGB", "Jammu and Kashmir Grameen Bank", "#004D40"),
        ("RRB_KTKGB", "Karnataka Grameena Bank", "#F57F17"),
        ("RRB_KGB", "Kerala Grameena Bank", "#1B5E20"),
        ("RRB_MHGB", "Maharashtra Gramin Bank", "#4A148C"),
        ("RRB_MPGB", "Madhya Pradesh Gramin Bank", "#BF360C"),
        ("RRB_MNRB", "Manipur Rural Bank", "#311B92"),
        ("RRB_MGRB", "Meghalaya Rural Bank", "#006064"),
        ("RRB_MIZRB", "Mizoram Rural Bank", "#33691E"),
        ("RRB_NLARB", "Nagaland Rural Bank", "#880E4F"),
        ("RRB_ODGB", "Odisha Grameen Bank", "#E65100"),
        ("RRB_PNGB", "Punjab Gramin Bank", "#01579B"),
        ("RRB_PYGB", "Puducherry Grama Bank", "#004D40"),
        ("RRB_RJGB", "Rajasthan Gramin Bank", "#B71C1C"),
        ("RRB_TNGB", "Tamil Nadu Grama Bank", "#1565C0"),
        ("RRB_TSGB", "Telangana Grameena Bank", "#6A1B9A"),
        ("RRB_TRGB", "Tripura Gramin Bank", "#33691E"),
        ("RRB_UPGB", "Uttar Pradesh Gramin Bank", "#C62828"),
        ("RRB_UKGB", "Uttarakhand Gramin Bank", "#2E7D32"),
        ("RRB_WBGB", "West Bengal Gramin Bank", "#00695C"),
    ]
    for code, label, color in rrb:
        banks.append(b(code, label, "Regional Rural Bank", color, None))

    # Foreign banks with presence in India (RBI Bank Links)
    banks += [
        b("ABBANK", "AB Bank Ltd.", "Foreign Bank", "#0D47A1", None),
        b("AMEX", "American Express Banking Corporation", "Foreign Bank", "#006FCF", None),
        b("ANZ", "Australia and New Zealand Banking Group Ltd.", "Foreign Bank", "#007DB3", None),
        b("BARCLAYS", "Barclays Bank Plc.", "Foreign Bank", "#00AEEF"),
        b("BOFA", "Bank of America", "Foreign Bank", "#012169", None),
        b("BBK", "Bank of Bahrain and Kuwait B.S.C.", "Foreign Bank", "#004F6E", None),
        b("BOCEYLON", "Bank of Ceylon", "Foreign Bank", "#FFD200", None),
        b("BOCHINA", "Bank of China Limited", "Foreign Bank", "#A71E32", None),
        b("SCOTIA", "Bank of Nova Scotia", "Foreign Bank", "#EC111A", None),
        b("BNPP", "BNP Paribas", "Foreign Bank", "#00965E"),
        b("CITI", "Citibank N.A.", "Foreign Bank", "#056DAE"),
        b("RABO", "Cooperative Rabobank U.A.", "Foreign Bank", "#FF6600", None),
        b("CREDAG", "Credit Agricole Corporate and Investment Bank", "Foreign Bank", "#00A94F", None),
        b("CTBC", "CTBC Bank Co., Ltd.", "Foreign Bank", "#E4002B", None),
        b("DBS", "DBS Bank India Limited", "Foreign Bank", "#CC0000"),
        b("DEUTSCHE", "Deutsche Bank A.G.", "Foreign Bank", "#0018A8"),
        b("DOHA", "Doha Bank Q.P.S.C", "Foreign Bank", "#8B1538", None),
        b("ENBD", "Emirates NBD Bank P.J.S.C", "Foreign Bank", "#003B70", None),
        b("FAB", "First Abu Dhabi Bank PJSC", "Foreign Bank", "#003DA5", None),
        b("FIRSTRAND", "FirstRand Bank Limited", "Foreign Bank", "#5C2D91", None),
        b("HSBC", "Hong Kong and Shanghai Banking Corporation Limited", "Foreign Bank", "#DB0011"),
        b("ICBC", "Industrial and Commercial Bank of China", "Foreign Bank", "#C8102E", None),
        b("IBK", "Industrial Bank of Korea", "Foreign Bank", "#0064A5", None),
        b("JPM", "J.P. Morgan Chase Bank N.A.", "Foreign Bank", "#117ACA", None),
        b("VTB", "JSC VTB Bank", "Foreign Bank", "#0D1A6D", None),
        b("HANA", "KEB Hana Bank", "Foreign Bank", "#0082CA", None),
        b("KOOKMIN", "Kookmin Bank", "Foreign Bank", "#E4002B", None),
        b("MASHREQ", "Mashreqbank PSC", "Foreign Bank", "#FFD500", None),
        b("MIZUHO", "Mizuho Bank Ltd.", "Foreign Bank", "#004C97", None),
        b("MUFG", "MUFG Bank, Ltd.", "Foreign Bank", "#E60012", None),
        b("NONGHYUP", "Nong Hyup Bank", "Foreign Bank", "#00A651", None),
        b("NATWEST", "NatWest Markets Plc", "Foreign Bank", "#42145F", None),
        b("MAYBANK", "PT Bank Maybank Indonesia TBK", "Foreign Bank", "#FFD100", None),
        b("QNB", "Qatar National Bank (Q.P.S.C.)", "Foreign Bank", "#831F2A", None),
        b("SBER", "Sberbank", "Foreign Bank", "#21A038", None),
        b("SBM", "SBM Bank (India) Limited", "Foreign Bank", "#C62828", None),
        b("SHINHAN", "Shinhan Bank", "Foreign Bank", "#0046AD", None),
        b("SOCGEN", "Societe Generale", "Foreign Bank", "#E6002E", None),
        b("SONALI", "Sonali Bank Ltd.", "Foreign Bank", "#FF6600", None),
        b("STANCHART", "Standard Chartered Bank", "Foreign Bank", "#006747"),
        b("SMBC", "Sumitomo Mitsui Banking Corporation", "Foreign Bank", "#004C97", None),
        b("UBS", "UBS AG", "Foreign Bank", "#E60000", None),
        b("UOB", "United Overseas Bank Limited", "Foreign Bank", "#002469", None),
        b("WOORI", "Woori Bank", "Foreign Bank", "#0064A5", None),
    ]

    order = {
        "Public Sector Bank": 0,
        "Private Sector Bank": 1,
        "Local Area Bank": 2,
        "Small Finance Bank": 3,
        "Payments Bank": 4,
        "Regional Rural Bank": 5,
        "Foreign Bank": 6,
    }
    banks.sort(key=lambda x: (order.get(x["category"], 99), x["label"].lower()))

    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(banks, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"Wrote {len(banks)} banks to {OUT}")


if __name__ == "__main__":
    main()
