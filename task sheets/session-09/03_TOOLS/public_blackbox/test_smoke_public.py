"""Student-safe smoke test, not the lecturer's hidden acceptance suite.
Run on running, fresh product DB:
HARBORFLOW_URL=http://127.0.0.1:8000 python -m pytest 03_TOOLS/public_blackbox -q
"""
import json, os, urllib.request

def req(method,path,payload=None):
    base=os.environ.get('HARBORFLOW_URL','http://127.0.0.1:8000')
    data=json.dumps(payload).encode() if payload is not None else None
    r=urllib.request.Request(base+path,method=method,data=data,headers={'Content-Type':'application/json'})
    with urllib.request.urlopen(r,timeout=8) as f:return f.status,json.load(f)

def test_health_contract():
    code,h=req('GET','/health')
    assert code==200 and h['status']=='ok' and h['rule_version'] in ('HF-V1','HF-V2')

def test_single_order_event_state_and_rule():
    order={'customer_id':'SMOKE','order_id':'SMK-001','carrier':'TEST','destination':'TEST',
           'priority':'standard','planned_delivery_at':'2027-01-18T10:00:00Z'}
    event={'customer_id':'SMOKE','order_id':'SMK-001','event_id':'SMK-E001',
           'event_time':'2027-01-17T10:00:00Z','status':'DELAYED','eta':'2027-01-18T12:00:00Z'}
    code,r=req('POST','/api/v1/import/orders',{'orders':[order]})
    assert code==200 and r['accepted']+r['duplicates']==1
    code,r=req('POST','/api/v1/import/events',{'events':[event]})
    assert code==200 and r['accepted']+r['duplicates']==1
    code,r=req('GET','/api/v1/exceptions?customer_id=SMOKE')
    assert code==200 and r['exceptions'][0]['delay_minutes']==120
    assert r['exceptions'][0]['severity']=='critical'
