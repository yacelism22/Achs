import openpyxl,csv,time,sys
t=time.time()
wb=openpyxl.load_workbook(sys.argv[1] if len(sys.argv)>1 else '/mnt/user-data/attachments/1ff9948e-16d7-5a1c-b8e0-79b903cbfa70/08ebfe97-202611_Consolidado_-_copia.xlsx',read_only=True,data_only=True)
ws=wb.worksheets[0]
K=[0,1,2,3,5,6,9,11,12,13,14,16,17,18,19,69,70,73,74,75,76,7,20,25]
with open('base.csv','w',newline='',encoding='utf8') as f:
    w=csv.writer(f)
    for i,r in enumerate(ws.iter_rows(values_only=True)):
        w.writerow(['' if r[k] is None else r[k] for k in K])
print(i,time.time()-t)
