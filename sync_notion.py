import os, json, time, urllib.request

TOKEN = os.environ['NOTION_TOKEN']
DATA_SOURCE_ID = '43d71e89-1e90-815a-a6d5-000bb34f1b27'
API_VERSION = '2025-09-03'
URL = f'https://api.notion.com/v1/data_sources/{DATA_SOURCE_ID}/query'

def api(payload):
    req = urllib.request.Request(URL, data=json.dumps(payload).encode(), headers={
        'Authorization': f'Bearer {TOKEN}', 'Notion-Version': API_VERSION,
        'Content-Type': 'application/json'
    })
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.loads(r.read())

def plain(prop):
    if not prop: return ''
    t = prop.get('type')
    if t == 'title': return ''.join(x.get('plain_text','') for x in prop.get('title',[]))
    if t == 'rich_text': return ''.join(x.get('plain_text','') for x in prop.get('rich_text',[]))
    if t == 'select': return (prop.get('select') or {}).get('name','')
    if t == 'status': return (prop.get('status') or {}).get('name','')
    return ''

rows=[]; cursor=None
while True:
    payload={'page_size':100}
    if cursor: payload['start_cursor']=cursor
    data=api(payload)
    for p in data.get('results',[]):
        props=p.get('properties',{})
        name=plain(props.get('Lote'))
        quadra=plain(props.get('Quadra'))
        numero=plain(props.get('Número do lote'))
        status=plain(props.get('Situação do lote'))
        cond=plain(props.get('Condomínio'))
        if cond and cond != 'Bosque Três Marias': continue
        if not name:
            name=f'Quadra {quadra} - Lote {numero}' if quadra and numero else 'Lote sem identificação'
        rows.append({'nome':name,'quadra':quadra,'numero':numero,'situacao':status,'url':p.get('url','')})
    if not data.get('has_more'): break
    cursor=data.get('next_cursor')
    if not cursor: break
rows.sort(key=lambda x:(x['quadra'], int(x['numero']) if x['numero'].isdigit() else 9999))
with open('lotes.json','w',encoding='utf-8') as f:
    json.dump({'atualizado_em':time.strftime('%Y-%m-%d %H:%M:%S UTC',time.gmtime()),'total':len(rows),'lotes':rows},f,ensure_ascii=False,indent=2)
print(f'{len(rows)} lotes sincronizados')
