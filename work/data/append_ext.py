import sys,json,csv,os,datetime
# usage: append_ext.py '<json list of {t,d,m,F}>'  -> watch_ext.csv (time_thai,mode,travel_day,route,train,first)
T=[('KMMLHM','C86'),('KMMLHM','C454'),('LHMEUM','C441'),('LHMEUM','C989'),('LHMEUM','C985'),('LHMEUM','C987'),
   ('EUMLHM','C88'),('EUMLHM','C442'),('EUMLHM','C374'),('EUMLHM','C988'),('LHMKMM','C396'),('LHMKMM','C644'),('LHMKMM','C640'),('LHMKMM','C456')]
rows=json.loads(sys.argv[1]);fn='watch_ext.csv'
seen=set()
if os.path.exists(fn):
    for r in csv.reader(open(fn,encoding='utf-8')):seen.add((r[0],r[2],r[3],r[4]))
new=not os.path.exists(fn);n=0
with open(fn,'a',newline='',encoding='utf-8') as f:
    w=csv.writer(f)
    if new:w.writerow(['time_thai','mode','travel_day','route','train','first'])
    for x in rows:
        assert len(x['F'])==14
        t=(datetime.datetime.strptime(x['t'][:19],'%Y-%m-%dT%H:%M:%S')+datetime.timedelta(hours=7)).strftime('%Y-%m-%d %H:%M:%S')
        for (rt,tr),v in zip(T,x['F']):
            k=(t,str(x['d']),rt,tr)
            if k in seen:continue
            seen.add(k);w.writerow([t,x['m'],x['d'],rt,tr,v]);n+=1
print('ext rows added',n)
