import json,concurrent.futures as cf,datetime as dt
from get import get
T='''PDI PTY PCN PFN PFL PHK PCM PMF PML PMX PCQ PCK PZC PNF PNI PYN PAXS PDO RCS NEA NAD NVG NZF NAC NAN NKX NRK NXP NIM NUV NMZ NUW NXJ NQP JFR JPC JQC JRS JRI JLS JMM NMI NCA NNY NPV NMT NOM NTG BXMX DIAX SPXX QQQX
BST BSTZ BDJ BOE BGY CII BME BMEZ ECAT BCAT BTZ HYT BIT BKT BGT BLW DSU FRA MUC MUE MUJ MVF MVT MYD MYI MYN MQY MQT MHD MUA BFK BLE BBN BTA BHK BGR BCX BUI BKN BYM BNY BFZ MPA MHN MIY EOS EOI ETG ETB ETV ETW ETY ETJ EXG EVT EVG EFR EFT EVF EIM EVN ENX EVV ETO ETX
GAB GDV GUT GGT GGN GRX GCV ECF BCV GLU GNT GGZ UTF RQI RNP RFI FOF PSF LDP PTA FAX IAF AWP AOD AGD IGD IGA IDE IHD IAE CHI CHY CSQ CHW CGO CCD CPZ HTD HPI HPF HPS PDT BTO JHS JHI HEQ USA ASG GAM ADX PEO CET EMF TEI FTF FPF FFA FAM FEO FIF FCT FEN MIN MMT MCR MGF MFM CXE CMU CIF CXH VKQ VMO VGM VTN VPV VCV VKI IIM VVR VTA OIA VLT VBF WIW WIA EHI HIX HIO SBI MMU PAI EMD GDO DMO SCD HYI IGI BWG
DNP DPG VGI KYN SRV TYG NML EMO CEM CTR THQ THW HQH HQL RVT RMT RGT SWZ EEA GF JOF TWN KF IFN CHN TDF MXF MXE CEE ERC ERH EAD EHI NRO NBH NHS NBB GOF GBAB AIF AFT ARDC BGB BGX BSL DSL DBL OPP RIV CLM CRF PIM PPT PMM PMO PCF MPV MCI CEV EDD EDF EDI MSD MSF CAF IIF APB SGF TTF JEQ JFC AEF LCM MCN SPE SOR LEO DSM DHF DMF KTF KSM KHI KMM KST MAV MHI HNW NIE NCV NCZ NFJ ACV AVK LGI ZTR ZF TSI PHT PHD VCF VFL FMN FMY FLC FFC PFD PFO DFP CIK DHY BHV BSD FGB FLL CBA IRR IGR IRL NRGX MIE MFV MGU MFD UTG TPZ TTP NDP DEX DDF VMM LOR LAZ'''.split(); T=sorted(set(T))
def f(t):
    p=get(t); 
    for n in ('X'+t+'X','XX'+t+'X' if len(t)==2 else 'X'+t+'XX'):
        v=get(n) if p else None
        if v and p.get('timestamp') and len(v.get('timestamp') or [])>500: 
            json.dump(p,open(f'cef/{t}.json','w')); json.dump(v,open(f'cef/{t}.nav.json','w')); return t,len(p['timestamp']),len(v['timestamp']),str(dt.date.fromtimestamp(v['timestamp'][0])),n
    return t,0 if not p else len(p.get('timestamp') or []),0,'',''
if __name__=='__main__':
    import io,contextlib
    with contextlib.redirect_stdout(io.StringIO()):
        with cf.ThreadPoolExecutor(6) as e: R=list(e.map(f,T))
    ok=[r for r in R if r[2]]; print(len(T),'asked',len(ok),'with NAV'); import collections; print(collections.Counter(r[3][:4] for r in ok)); print(ok[:6]); print('no NAV',[r[0] for r in R if not r[2] and r[1]>500][:80])
