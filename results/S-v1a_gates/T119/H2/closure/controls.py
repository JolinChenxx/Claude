import csv
import json
from pathlib import Path
import sys

from verify import verify

folder,library=map(Path,sys.argv[1:3])
sample=None
for path in folder.glob("closure_*.csv"):
    with path.open(newline="") as stream:
        for row in csv.reader(stream):
            if row[0]=="limit" and 0<float(row[-1])<1:
                sample=tuple(map(int,row[1:4]))
                break
    if sample:
        break
assert sample
step,i,j=sample
controls=[("input",sample,0,"eligibility"),("limit",sample,7,"dmd"),
          ("limit",sample,9,"ok"),("limit",sample,10,"sc")]
result=[]
for table,key,column,expected_first in controls:
    try:
        verify(folder,library,mutate=(table,key,column))
    except AssertionError as exc:
        msg=repr(exc.args)
        assert expected_first in msg,(expected_first,msg)
        result.append(dict(table=table,key=key,column=column,first_failure=msg))
    else:
        raise AssertionError((table,key,column,"unexpected acceptance"))
print(json.dumps(result,indent=2))
