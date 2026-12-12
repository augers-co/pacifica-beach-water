"""Check 5: laboratory method recorded for enterococcus at Linda Mar Beach #5, by year (ceden_raw)."""
import sqlite3, pandas as pd
c=sqlite3.connect('/mnt/user-data/uploads/pacifica-beach-water/data/pacifica.db')
d=pd.read_sql("select substr(SampleDate,1,4) year, MethodName, LabAgency, count(*) n, min(substr(SampleDate,1,10)) first_date, max(substr(SampleDate,1,10)) last_date from ceden_raw where StationCode='Linda Mar Beach #5' and Analyte='Enterococcus' group by 1,2,3 order by 1,2,3",c)
d.to_csv('check5_method_by_year.csv',index=False)
print(d.to_string())
print(pd.read_sql("select MethodName,count(*) from ceden_raw where StationCode='Linda Mar Beach #5' and Analyte='Enterococcus' group by 1",c))
print('null/blank method rows:',pd.read_sql("select count(*) from ceden_raw where StationCode='Linda Mar Beach #5' and Analyte='Enterococcus' and (MethodName is null or MethodName='')",c).iloc[0,0])
