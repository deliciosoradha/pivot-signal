#!/usr/bin/env python3
"""Pivot Signal free prototype: public OSINT only, MPP-ready 402 stub."""
import hashlib, json, time, urllib.request, urllib.parse

def get(url, tries=3):
    # Retry with exponential backoff: a transient source failure must not
    # silently degrade a paid live signal to UNMEASURED on the first blip.
    last=None
    for i in range(tries):
        try:
            req=urllib.request.Request(url,headers={'User-Agent':'PivotSignal/0.1.1'})
            with urllib.request.urlopen(req,timeout=15) as r: return json.load(r)
        except Exception as e:
            last=e
            if i<tries-1: time.sleep(0.5*(2**i))
    raise last

def polymarket():
    q=urllib.parse.quote('Cuba leader Miguel Diaz-Canel in US custody')
    d=get(f'https://gamma-api.polymarket.com/public-search?q={q}')
    ev=(d.get('events') or [{}])[0]
    return {'title':ev.get('title'),'volume':ev.get('volume'),
      'markets':[{'q':m.get('question'),'prices':m.get('outcomePrices')} for m in ev.get('markets',[])[:5]]}

def airspace():
    # OpenSky public ADS-B, Cuba bbox
    d=get('https://api.adsb.lol/v2/point/21.5/-79.5/250')
    s=d.get('ac') or []
    return {'aircraft_public_adsb':len(s),'sample_callsigns':[x.get('flight','').strip() for x in s[:10] if x.get('flight')]}

def weather():
    d=get('https://wttr.in/Havana?format=j1')
    c=(d.get('current_condition') or [{}])[0]
    return {'havana_current':{k:c.get(k) for k in ('temp_C','windspeedKmph','winddirDegree','precipMM','weatherDesc')}}

def telecom():
    # RIPEstat public BGP visibility for Cuba AS27725 (ETECSA) - public routing only
    d=get('https://stat.ripe.net/data/routing-status/data.json?resource=AS27725')
    return {'bgp':d.get('data')}

def snap():
    out={'ts':int(time.time()),'market':'https://poly.market/zHIjBD6','tier':'free-delayed','mpp':'402-ready'}
    for k,f in [('polymarket',polymarket),('airspace',airspace),('weather',weather),('telecom',telecom)]:
        t0=time.time()
        try:
            out[k]=f(); out[k]['_status']='OK'; out[k]['_latency_ms']=round((time.time()-t0)*1000)
        except Exception as e:
            out[k]={'status':'UNMEASURED','error':type(e).__name__,
                    '_latency_ms':round((time.time()-t0)*1000)}
    out['pivot_score']=None  # calibrated only with labeled history; never invent
    out['sha256']=hashlib.sha256(json.dumps(out,sort_keys=True).encode()).hexdigest()
    return out

if __name__=='__main__': print(json.dumps(snap(),indent=2))
