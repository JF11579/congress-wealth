"""Match a disclosed holding to a listed company and its industry (rules: NOTES.md, 2026-12-22)."""
import csv
import json
import re

F, IT, HC, EN, UT, CO, IN, CD, CS, MA, RE = ("Financials", "Information Technology", "Health Care", "Energy", "Utilities",
    "Communication Services", "Industrials", "Consumer Discretionary", "Consumer Staples", "Materials", "Real Estate")

# Exchange-list industry (start of its name) -> sector, for companies outside the S&P 500; first match wins
INDUSTRY = [
    (HC, "Biotechnology|Medical|Misc Health|Ophthalmic|Precision Instr| Medicinal|Managed Health|Hospital|Pharma|Other Pharma"),
    (EN, "Oil|Coal|Integrated oil|Natural Gas Dist"), (UT, "Electric Util|Power Gen|Water Supply"),
    (RE, "Real Estate"), (F, "Bank|Major Bank|Commercial Bank|Savings|Finance|Invest|Life Ins|Property-Cas|Specialty Ins|Accident"),
    (IT, "Computer|EDP|Electrical Prod|Semicond|Radio|Electronic Comp|Retail: Computer|Telecommunications Eq"),
    (CO, "Advertis|Broadcast|Movies|Cable|Publishing|Telecomm|Television"),
    (MA, "Forest|Major Chem|Metal Mining|Other Metals|Precious|Agricultural Chem|Aluminum|Containers|Specialty Chem|Paints|Steel|Mining|Paper"),
    (CS, "Beverages|Farming|Food|Packaged|Package Goods|Meat|Tobacco"),
    (IN, "Aerospace|Military|Air Freight|Building Prod|Business Serv|Diversified Comm|Engineering|Environmental|Fluid|Industrial|"
         "Marine|Metal Fab|Misc Corp|Professional|Railroads|Transportation|Trucking|Water Sewer|Office Equip|Construction"),
    (CD, "Apparel|Auto|Catalog|Clothing|Consumer|Department|Garments|Home|Hotels|Motor|Other Cons|Other Spec|Recreational|"
         "Rental|Restaurants|Retail|Services-Misc|Shoe|Plastic"),
]

# Ticker -> sector where the exchange list's label is missing or plainly wrong
FIX = {CO: "SIRI SPOT TME BIDU SNAP TTD FUBO LION SPHR MSGE LLYVA LLYVK BATRA BATRK FWONA FWONK GOGO VOD TLK RBLX SE",
       CD: "BABA MELI JD TOL W RVLV GRPN LGIH VAC SONY CZR H FLL RIVN NIO STLA WKHS LOPE KTB PVH VFC OXM SPB QS NWL HRB",
       F: "HQY WEX FLYW FCFS TOST PWP MARA BRK.A SOFI JEF", IT: "SAP DLB ENPH SPWR FN DLX NOVT PAR AZTA VUZI",
       RE: "SHO COMP LAMR", IN: "RTO RBA AAL FBIN UFPI AXON HEI.A CDRE RUN CODI RRX WSO HLMN", EN: "MPLX LNG WES EPD DTM NGL TRP AM CCJ SMR AESI ENB",
       HC: "ICCC PHR GDRX NEO BRKR", UT: "MDU NGG BIP", CS: "BTI UL HLN COTY PFGC USFD BJ CENTA CTVA TAP", MA: "BHP NTR FMC ARIS MTX EAF"}
FIX = {t: s for s, ts in FIX.items() for t in ts.split()}

# Renamed, bought, foreign or other companies missing from the lists: ticker -> (company, sector)
OTHER = {
    F: "BRKB=Berkshire Hathaway;AHL.C=Aspen Insurance;BRK/B=Berkshire Hathaway;MMC=Marsh McLennan;BK=BNY Mellon;AZSEY=Allianz;AAGIY=AIA;BCLYF=Barclays;BNCN=BNC Bancorp;DBSDF=DBS;DBSDY=DBS;FCNCB=First Citizens;"
       "FCNCA=First Citizens;FI=Fiserv;FISV=Fiserv;FNMA=Fannie Mae;GBOOY=Banorte;HTLF=Heartland Financial;MBFJF=Mitsubishi UFJ;OZRK=Bank OZK;PNGAY=Ping An;"
       "PSHZF=Pershing Square;RSNHF=Resona;SCHW$D=Charles Schwab;BAC$L=Bank of America;SNV=Synovus;SQ=Block;XYZ=Block;TCBI=Texas Capital;"
       "UNCFF=UniCredit;STI=SunTrust;BBT=BB&T;AVDX=AvidXchange;BRK-B=Berkshire Hathaway;BRK.A=Berkshire Hathaway;BRK.B=Berkshire Hathaway",
    HC: "ANTM=Elevance Health;PDCO=Patterson;AGN=Allergan;AET=Aetna;AVNS=Avanos;BIVV=Bioverativ;CFN=CareFusion;CHGCY=Chugai;CRNX=Crinetics;CVRS=Corindus;ESLOY=EssilorLuxottica;"
        "ESRX=Express Scripts;EXAS=Exact Sciences;HOLX=Hologic;IMGN=ImmunoGen;LAB=Standard BioTools;OGN=Organon;RHHBY=Roche;"
        "SDZNY=Sandoz;SGIOY=Shionogi;SONVY=Sonova;UCBJY=UCB;TCNNF=Trulieve",
    EN: "CEQP=Crestwood;SHLX=Shell Midstream;SUN=Sunoco;TCP=TC PipeLines;WPX=WPX Energy;AHGP=Alliance Holdings;AMGP=Antero Midstream;ANDX=Andeavor Logistics;BPL=Buckeye;CTRA=Coterra;DM=Dominion Midstream;DPM=DCP Midstream;"
        "EQGP=EQT GP;EQM=EQT Midstream;ERF=Enerplus;ET=Energy Transfer;ETE=Energy Transfer;ETP=Energy Transfer;MMP=Magellan;MRO=Marathon Oil;"
        "NBLX=Noble Midstream;NS=NuStar;NSH=NuStar;PHX=PHX Minerals;PSXP=Phillips 66 Partners;RDS.A=Shell;RDS.B=Shell;SHEL=Shell;RMP=Rice Midstream;"
        "SSLTY=Santos;SXL=Sunoco Logistics;THNPY=Technip Energies;TOT=TotalEnergies;TTE=TotalEnergies;VLP=Valero Partners;WFT=Weatherford;"
        "WGP=Western Midstream;WPZ=Williams",
    UT: "AES=AES;BIPC=Brookfield Infrastructure;BIP=Brookfield Infrastructure;ENGQF=Engie;EONGY=E.ON;IBDSF=Iberdrola;NEP=NextEra Partners;NWE=NorthWestern;"
        "XNGSY=ENN Energy;PNM=PNM Resources",
    CO: "LGF-B=Lions Gate;VIAC=Paramount;DPDM=Dolphin Digital;ATVI=Activision;CTL=Lumen;LUMN=Lumen;DISCA=Warner Bros. Discovery;WBD=Warner Bros. Discovery;EA=Electronic Arts;FB=Meta;META=Meta;KKPNY=KPN;"
        "LBRDA=Liberty Broadband;LBRDK=Liberty Broadband;LGF.B=Lions Gate;LSXMA=Liberty SiriusXM;NTDOY=Nintendo;ORAN=Orange;"
        "TCEHY=Tencent;TCTZF=Tencent;TWTR=Twitter;GOOG=Alphabet;GOOGL=Alphabet;DISH=Dish Network",
    IT: "FEYE=FireEye;INST=Instructure;JNPR=Juniper;CNSWF=Constellation Software;CREE=Wolfspeed;CTXS=Citrix;DASTY=Dassault Systemes;DAY=Dayforce;DVMT=Dell;DSCSY=Disco;EVBG=Everbridge;"
        "LOGM=LogMeIn;NUAN=Nuance;RNWK=RealNetworks;TMVWY=TeamViewer",
    IN: "ACA=Arcosa;BOIVF=Bollore;UHAL=U-Haul;ABB=ABB;ACSAY=ACS;ADPVV=ADP;ALFVY=Alfa Laval;ASAZY=Assa Abloy;ATLKY=Atlas Copco;BLD=TopBuild;CBZ=CBIZ;DPSGY=Deutsche Post;"
        "EADSY=Airbus;EPOAY=Epiroc;FINMF=Leonardo;GOL=Gol;GTLS=Chart Industries;KMTUY=Komatsu;LLL=L3Harris;ROLL=RBC Bearings;RNMBF=Rheinmetall;RTN=RTX;"
        "RTX=RTX;UTX=RTX;RYAOF=Ryanair;SBGSF=Schneider Electric;SBGSY=Schneider Electric;SMEGF=Siemens Energy;SOMLY=Secom;THR=Thermon;"
        "UHALB=U-Haul;TTNDY=Techtronic;WTSHF=Westshore;ACVA=ACV Auctions",
    CD: "HBI=Hanesbrands;LTRPA=Liberty TripAdvisor;QRTEP=QVC;BABAF=Alibaba;FRCOY=Fast Retailing;GPS=Gap;GAP=Gap;HESAF=Hermes;HSHCY=Haier;LVMUY=LVMH;LVNTA=Liberty Interactive;ODP=ODP;PCLN=Booking;"
        "PCRFY=Panasonic;QVCA=QVC;QVCGA=QVC;TPH=Tri Pointe;TTM=Tata Motors",
    CS: "CABGY=Carlsberg;KVUE=Kenvue;LRLCY=L'Oreal;NSRGY=Nestle;PRNDY=Pernod Ricard;SVNDY=Seven & i;UN=Unilever;UTZ=Utz",
    MA: "AIQUY=Air Liquide;BBL=BHP;FQVLF=First Quantum;NVZMY=Novonesis;PX=Linde;LIN=Linde;RDSMY=DSM;SOUHY=South32;SYIEY=Symrise;TXI=Texas Industries;"
        "X=U.S. Steel",
    RE: "DBRG=DigitalBridge;ELME=Elme;EQR=Equity Residential;HCN=Welltower;WELL=Welltower;NSA=National Storage;PCH=PotlatchDeltic;RHP=Ryman",
}
OTHER = {p.split("=")[0]: (p.split("=")[1], s) for s, ps in OTHER.items() for p in ps.split(";")}

# Tickers used by another company at the time: (words in the filing's name, company, sector)
REUSED = [("barrick", "Barrick Mining", MA), ("barnes group", "Barnes Group", IN), ("synergetics", "Synergetics", HC), ("anadarko", "Anadarko", EN),
          ("royal bank of scotland", "NatWest", F), ("aegon", "Aegon", F), ("cys investments", "CYS Investments", RE)]

DEFENSE = set("LDOS SAIC CACI BAH PSN KBR PLTR RTX LLL FINMF RNMBF EADSY AVAV KTOS DCO HEI HEI.A MRCY CW BWXT RKLB SARO".split())
FUND = (r"\bETF|\bETN|\bfunds?\b|iShares|SPDR|Vanguard|PowerShares|WisdomTree|ProShares|First Trust|\bindex\b|Bitcoin|Ethereum|Closed.End|"
        r"municipal|Nuveen|Eaton Vance|Cornerstone Strat|ClearBridge|Gabelli Div|Cohen & Steers (Closed|Tax)|abrdn|Virtus Art|MuniAssets|portfolio|"
        r"Highland Global|Western Asset|Dividend & Income Trust")
SHARES = {"ST", "OP", "RS", "PS", "", "Corporate Securities Stock", "Corporate Securities Stock Option"}


class Matcher:
    def __init__(self, folder):
        self.sp = {r["Symbol"]: r for r in csv.DictReader(open(f"{folder}/sp500.csv"))}
        self.ex = {r["symbol"].replace("/", "."): r for x in ("nasdaq", "nyse", "amex") for r in json.load(open(f"{folder}/{x}.json"))}
        self.by_name = {}
        for t, r in list(self.ex.items()) + list(self.sp.items()):
            self.by_name.setdefault(self.key(r.get("name") or r["Security"]), t)

    @staticmethod
    def key(name):
        name = re.sub(r"\[\w+\]|\([^)]*\)| Filer comment.*| Description:.*", " ", name)
        name = re.split(r"(?i) (class|common|ordinary|american dep|sponsored|unsponsored|adr|ads|series|- )", name)[0]
        return re.sub(r"[^a-z0-9]|\b(inc|corporation|corp|company|co|plc|ltd|limited|the|incorporated|lp|nv|sa|new)\b", "", name.lower().replace(".", ""))

    @staticmethod
    def ticker(name):
        name = re.split(r" (Filer comment|Description):?", name)[0]
        found = [t.upper() for t in re.findall(r"\(([A-Za-z][A-Za-z.\-/$]{0,6})\)", name) if t.upper() not in ("NYSE", "NASDAQ", "REIT", "DE", "THE", "NEW", "ADR")]
        lead = re.match(r"([A-Z][A-Z.\-/]{0,5}) ?- ?\S", name)
        return found[0] if found else lead[1] if lead else None

    def match(self, name, kind):
        """(ticker, company, sector, defense?) for shares of a listed company; None if a fund, private or not found"""
        if kind not in SHARES or re.search(FUND, name, re.I):
            return None
        for words, company, sector in REUSED:
            if words in name.lower():
                return company, company, sector, False
        t = self.ticker(name)
        if t in OTHER:
            return t, *OTHER[t], t in DEFENSE
        if t not in self.sp and t not in self.ex:
            t = self.by_name.get(self.key(name))
            if not t or len(self.key(name)) < 4:
                return None
            if t in OTHER:
                return t, *OTHER[t], t in DEFENSE
        if t in self.sp:
            r = self.sp[t]
            return t, r["Security"], r["GICS Sector"], t in DEFENSE or "Aerospace" in r["GICS Sub-Industry"]
        r = self.ex[t]
        if re.search(FUND, r["name"], re.I):
            return None
        sector = FIX.get(t) or next((s for s, p in INDUSTRY if re.match(p, r["industry"])), None)
        return t, r["name"], sector, t in DEFENSE
