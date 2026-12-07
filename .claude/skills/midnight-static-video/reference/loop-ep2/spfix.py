import json
d=json.load(open('/tmp/claude-0/spD.json'))
d.update({'déjà':'day','déjà vu':'day zhah voo','vu.':'voo','sleepyhead.':'sleepy head','Maple':'maple','sixteen.':'sixteen',"That's":'that is','sleepyhead,':'sleepy head',"Ethan's":'ethan s','sleepyhead':'sleepy head',"You've":'you have','Fifth.':'fifth','fourteenth.':'fourteenth','fourteenth':'fourteenth','Moms':'moms',"van's":'vans'})
json.dump(d,open('/tmp/claude-0/lp2/spE.json','w'))
