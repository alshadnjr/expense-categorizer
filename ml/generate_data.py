import csv
import random

random.seed(42)

TEMPLATES = {
    "Food": [
        "STARBUCKS #{}", "MCDONALD'S #{}", "CHIPOTLE #{}", "DOMINO'S PIZZA #{}",
        "SUBWAY #{}", "PANERA BREAD #{}", "WHOLE FOODS MKTPL #{}", "TRADER JOE'S #{}",
        "KROGER #{}", "SAFEWAY #{}", "WALMART GROCERY #{}", "COSTCO WHOLESALE #{}",
        "ALDI #{}", "PIZZA HUT #{}", "TACO BELL #{}", "WENDY'S #{}",
        "BURGER KING #{}", "DUNKIN #{}", "IN-N-OUT #{}", "CHICK-FIL-A #{}",
        "JIMMY JOHN'S #{}", "PAPA JOHNS #{}", "DAIRY QUEEN #{}", "FIVE GUYS #{}",
        "DENNY'S #{}", "IHOP #{}", "CHEESECAKE FACTORY #{}", "OLIVE GARDEN #{}",
        "RED LOBSTER #{}", "TEXAS ROADHOUSE #{}", "OUTBACK STEAKHOUSE #{}",
        "CHILI'S #{}", "APPLEBEE'S #{}", "PANDA EXPRESS #{}", "SUSHI BAR #{}",
        "P.F. CHANG'S #{}", "SHAKE SHACK #{}", "SWEETGREEN #{}",
        "BLUE BOTTLE COFFEE #{}", "PEET'S COFFEE #{}", "DUTCH BROS #{}",
        "7-ELEVEN #{}", "QUIKTRIP #{}", "WAWA #{}",
        "MCDONALDS #{}", "STARBUCKS CARD #{}", "COFFEE BEAN #{}", "CARIBOU #{}",
        "TIM HORTONS #{}", "JERSEY MIKE'S #{}",
    ],
    "Rent": [
        "RENT PAYMENT", "APARTMENT RENT", "PROPERTY MGMT CO.",
        "RENT COLLECTION", "LANDLORD PAYMENT", "MONTHLY RENT",
        "LEASE PAYMENT", "PROPERTY MANAGEMENT", "RENTAL PAYMENT",
        "APARTMENT RENTAL", "RENT INC.",
    ],
    "Transport": [
        "UBER TRIP {}", "LYFT RIDE {}", "UBER EATS #{}",
        "SHELL OIL #{}", "EXXONMOBIL #{}", "CHEVRON #{}",
        "BP GAS #{}", "CIRCLE K #{}", "SPEEDWAY #{}",
        "MTA TICKET", "NYC TRANSIT", "PARKING METER",
        "TOLL ROAD CHARGE", "GAS STATION #{}", "SUNOCO #{}",
        "MARATHON GAS #{}", "PHILLIPS 66 #{}", "VALERO #{}",
        "AMTRAK TICKET", "SOUTHWEST AIRLINES", "DELTA AIRLINES",
        "UNITED AIRLINES", "AMERICAN AIRLINES", "LYFT #{}",
        "TAXI SERVICE", "PARKING GARAGE #{}", "EZPASS TOLL",
        "FERRY TICKET", "GREYHOUND BUS", "UBER TRIP",
        "LYFT RIDE",
    ],
    "Subscriptions": [
        "NETFLIX.COM", "SPOTIFY USA", "HULU SUBSCRIPTION",
        "DISNEY+ SUB", "HBOMAX.COM", "APPLE.COM/BILL",
        "YOUTUBE PREMIUM", "ADOBE CREATIVE CLD", "MICROSOFT 365",
        "DROPBOX.COM", "ICLOUD+ STORAGE", "AMAZON PRIME MEMB",
        "MIDJOURNEY SUB", "AWS PAYMENT", "GITHUB.COM",
        "SLACK SUBSCRIPTION", "ZOOM.US PAYMENT", "NOTION SUB",
        "CANVA PRO", "PANDORA PREMIUM", "PELOTON SUBSCRIPTION",
        "CALM SUBSCRIPTION", "HEADSPACE SUB", "DUOLINGO PLUS",
        "CRUNCHYROLL SUB", "PARAMOUNT+ SUB", "PEACOCK TV SUB",
        "SUBSCRIPTION FEE", "MEMBERSHIP RENEWAL",
    ],
    "Shopping": [
        "AMAZON.COM*A1B2C3", "WALMART #{}", "TARGET #{}",
        "AMAZON PRIME NOW #{}", "BEST BUY #{}", "NORDSTROM RACK #{}",
        "H&M #{}", "ZARA #{}", "IKEA #{}",
        "HOMEDEPOT #{}", "LOWES #{}", "MACY'S #{}",
        "KOHL'S #{}", "TJ MAXX #{}", "MARSHALLS #{}",
        "ROSS #{}", "EBAY.COM",
        "ETSY.COM", "NORDSTROM #{}", "BARNES NOBLE #{}",
        "COSTCO #{}", "SAM'S CLUB #{}", "DOLLAR TREE #{}",
        "FOREVER 21 #{}", "GAP #{}", "OLD NAVY #{}",
        "NIKE.COM", "ADIDAS.COM", "DICK'S #{}",
        "AMAZON.COM*PURCHASE", "EBAY PURCHASE", "WISH.COM",
    ],
    "Utilities": [
        "ACH ELECTRIC CO", "PGE CUSTOMER SVC", "DUKE ENERGY CO",
        "CON EDISON BILL", "AT&T WIRELESS", "VERIZON WIRELESS",
        "T-MOBILE USA", "COMCAST CABLE", "SPECTRUM PAYMENT",
        "WATER BILL PMT", "GAS COMPANY PAY", "NATIONAL GRID",
        "DOMINION ENERGY", "SOUTHERN CO PAID", "EXELON CORP",
        "CENTURYLINK BILL", "XFINITY INTERNET", "WINDSTREAM BILL",
        "MUNICIPAL WATER", "WASTE MGMT COLL", "RECOLOGY PAYMENT",
        "ELECTRIC BILL", "CABLE BILL", "INTERNET SERVICE",
    ],
    "Entertainment": [
        "AMC THEATRES #{}", "REGAL CINEMAS #{}", "ROBLOX PURCHASE",
        "STEAM PURCHASE", "XBOX LIVE", "PLAYSTATION PLUS",
        "CINEMARK MOVIES #{}", "TOP GOLF #{}", "BOWLERO #{}",
        "MINI GOLF #{}", "ARCADE #{}", "MOVIE TICKET",
        "CONCERT TICKET", "BOWLING ALLEY #{}", "LASER TAG #{}",
        "ZOO ADMISSION", "MUSEUM TICKET", "AQUARIUM TICKET",
        "LIVENATION TICKET", "TICKETMASTER PURCHASE", "NBA TICKET",
        "MLB TICKET", "NFT PURCHASE",
    ],
    "Health": [
        "CVS PHARMACY #{}", "WALGREENS #{}", "WALMART PHARMACY #{}",
        "DUANE READE #{}", "DOCTOR VISIT COPAY", "DENTAL ASSOC PAY",
        "OPTUM RX", "UNITEDHEALTH PMT", "KAISER PERM COPAY",
        "LAB CORP PAYMENT", "RITE AID #{}", "MEDICAL CLINIC PMT",
        "PHYSICAL THERAPY", "VISION CENTER", "EYE EXAM",
        "CHIROPRACTOR PMT", "PSYCHIATRIST VISIT", "THERAPY SESSION",
        "URGENT CARE #{}", "HOSPITAL VISIT COPAY", "SPECIALIST COPAY",
        "BLOOD WORK LAB", "RADIOLOGY PAYMENT", "AMBULANCE FEE",
        "HEALTH INSURANCE", "DENTAL INSURANCE",
    ],
    "Income": [
        "SALARY DEPOSIT", "DIRECT DEPOSIT PAY", "PAYROLL DEPOSIT",
        "INTEREST DEPOSIT", "DIVIDEND PAYMENT", "FREELANCE PAYMENT",
        "VENMO TRANSFER", "PAYPAL TRANSFER", "BANK INTEREST",
        "REFUND DEPOSIT", "TAX REFUND", "BONUS DEPOSIT",
        "COMMISSION PAY", "SIDE GIG PAYMENT", "CONTRACTOR PAY",
        "DIVIDEND PAYOUT", "CAPITAL GAINS", "GIFT RECEIVED",
        "DEPOSIT FROM SAVINGS", "PAYCHECK DIRECT DEPOSIT",
    ],
    "Other": [
        "ATM WITHDRAWAL", "CASH WITHDRAWAL", "CHECK DEPOSIT",
        "FOREIGN TRANS FEE", "SERVICE CHARGE", "TRANSFER TO SAVINGS",
        "CREDIT CARD PMT", "LOAN PAYMENT", "ATM FEE",
        "WIRE TRANSFER", "ACH TRANSFER", "ATM #{}",
        "BANK FEE", "INTEREST CHARGE", "OVERDRAFT FEE",
        "CHECK #{}", "MONEY ORDER", "CERTIFIED CHECK",
        "ACCOUNT TRANSFER", "BALANCE TRANSFER",
    ],
}

def generate_dataset(target=800):
    rows = []
    # Cycle through all templates to ensure broad coverage
    for cat, templates in TEMPLATES.items():
        for tmpl in templates:
            for variant in range(3):
                suffix = random.randint(100, 9999)
                desc = tmpl.format(suffix)
                rows.append({"description": desc, "category": cat})

    # Shuffle and trim to target
    random.shuffle(rows)
    return rows[:target]

def main():
    rows = generate_dataset(800)
    with open("transactions_train.csv", "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=["description", "category"])
        writer.writeheader()
        writer.writerows(rows)
    print(f"Generated {len(rows)} transactions → transactions_train.csv")

if __name__ == "__main__":
    main()
