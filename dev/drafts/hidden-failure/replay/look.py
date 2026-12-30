import json,sys
def items(f):
    for l in open(f,encoding='utf-8'):
        try: j=json.loads(l)
        except ValueError: continue
        c=j.get('message',{}).get('content')
        if isinstance(c,str): yield j['type'],'text',None,c; continue
        for x in c or []:
            t=x.get('type')
            if t=='tool_use': yield j['type'],'use',x['id'],json.dumps(x['input'],ensure_ascii=False) if x['name']!='Bash' else x['input'].get('command','')
            elif t=='tool_result': d=x['content']; yield j['type'],'result',x['tool_use_id'],d if isinstance(d,str) else ''.join(y.get('text','') for y in d)
            elif t=='text': yield j['type'],'text',None,x['text']
if __name__=='__main__':
    for r in items(sys.argv[1]): print('#',r[0],r[1],r[2] or '','\n',r[3][:1500])
