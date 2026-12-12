from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
F="Arial"
wb=Workbook(); ws=wb.active; ws.title="แผนจองวันจริง"
hf=Font(name=F,bold=True,color="FFFFFF",size=10); hfill=PatternFill("solid",fgColor="1F3864")
thin=Side(style="thin",color="BFBFBF"); bd=Border(left=thin,right=thin,top=thin,bottom=thin)
bl=Font(name=F,size=10); bo=Font(name=F,bold=True,size=10)
warn=PatternFill("solid",fgColor="FCE4D6"); ok=PatternFill("solid",fgColor="E2EFDA"); grey=PatternFill("solid",fgColor="F2F2F2")
ws["A1"]="แผนจองตั๋วรถไฟ 12306 วันจริง ทริปยูนนาน 25–31 ธ.ค. 2026 (ผู้โดยสาร 2 คน: THANABAT SUWAROT, SEEDA RATCHANEEKORN)"; ws["A1"].font=Font(name=F,bold=True,size=12)
ws["A2"]="เวลาทั้งหมดเป็นเวลาไทย (เวลาจีนช้ากว่า 1 ชม.) เวลาเปิดจองและเวลาเดินทางดึงจากหน้าค้นหา 12306 ของวันที่ 20 ธ.ค. เมื่อ 6 ธ.ค. 2026 ตารางเวลาของวันเดินทางจริงอาจต่างได้ ควรตรวจซ้ำก่อนจอง"; ws["A2"].font=Font(name=F,italic=True,size=9)
ws["A3"]="หมายเหตุ: 12306 แสดงเวลาปักกิ่ง (UTC+8) เวลาไทย = เวลาจีน ลบ 1 ชม. คอลัมน์ 'เวลาเปิดจอง' มีทั้งเวลาจีนและเวลาไทย; เวลาออก/ถึงของรถเป็นเวลาจีนท้องถิ่น"; ws["A3"].font=Font(name=F,italic=True,size=9)
heads=["เที่ยวรถ","ลำดับ","สถานีต้นทาง (EN)","สถานีต้นทาง (中文)","สถานีปลายทาง (EN)","สถานีปลายทาง (中文)","วันเดินทาง","เวลาออก (เวลาจีน)","เวลาถึง (เวลาจีน)","วันจอง (วันเปิดขาย)","เวลาเปิดจอง (เวลาจีน)","เวลาเปิดจอง (เวลาไทย)","เงื่อนไขการจอง","งานอัตโนมัติที่ตั้งไว้ (เวลาไทย)","เวลางานตรงกับเวลาเปิดไหม","หมายเหตุ"]
HR=5
for i,h in enumerate(heads,1):
    c=ws.cell(row=HR,column=i,value=h); c.font=hf; c.fill=hfill; c.border=bd; c.alignment=Alignment(horizontal="center",vertical="center",wrap_text=True)
K=("Kunming","昆明"); L=("Lijiang","丽江"); S=("Shangri-La","香格里拉")
cond1="ชั้น 1 เท่านั้น ที่นั่ง A+C; ถ้าชั้น 1 เต็ม หยุดและแจ้งผู้ใช้ ไม่ลดเป็นชั้น 2"
cond396="ชั้น 1 เท่านั้น ที่นั่ง D+F (เปลี่ยนจาก A+C ตามคำสั่ง 6 ธ.ค.); ถ้าชั้น 1 เต็ม หยุดและแจ้งผู้ใช้ ไม่ลดเป็นชั้น 2"
cond2="ชั้น 1 ที่นั่ง A+C ก่อน; ถ้าขบวนนั้นชั้น 1 หมด ยอมชั้น 2 ได้ เฉพาะ D+F เท่านั้น (ยึดขบวนตามลำดับก่อน); ถ้าไม่มีทั้งสองชั้น หยุดและแจ้งผู้ใช้ (เงื่อนไขใหม่ 6 ธ.ค. สำหรับ C88/C441)"
legs=[
 ("ขา 1 คุนหมิง→ลี่เจียง",K,L,"26 ธ.ค. 2026","12 ธ.ค. 2026","14:30","13:30",
  [("C86","10:15","13:44","หลัก"),("C454","10:29","14:43","สำรอง")],"12 ธ.ค. 13:20","ตรง: เปิด 14:30 จีน = 13:30 ไทย (ยืนยันจากการจองจริงวันนี้)"),
 ("ขา 2 ลี่เจียง→แชงกรีล่า",L,S,"29 ธ.ค. 2026","15 ธ.ค. 2026","16:15","15:15",
  [("C441","07:50","09:25","หลัก"),("C989","07:30","08:54","สำรอง"),("C985","09:41","11:22","สำรอง"),("C987","12:05","13:18","สำรอง")],"15 ธ.ค. 15:05 (C441)","ตรง: เปิด 16:15 จีน = 15:15 ไทย"),
 ("ขา 3 แชงกรีล่า→ลี่เจียง",S,L,"29 ธ.ค. 2026","15 ธ.ค. 2026","15:00","14:00",
  [("C88","17:25","18:35","หลัก"),("C442","19:02","20:15","สำรอง"),("C374","15:25","16:48","สำรอง"),("C988","15:01","16:14","สำรอง")],"15 ธ.ค. 13:50 (C88)","ตรง: เปิด 15:00 จีน = 14:00 ไทย"),
 ("ขา 4 ลี่เจียง→คุนหมิง",L,K,"30 ธ.ค. 2026","16 ธ.ค. 2026","16:15","15:15",
  [("C396","09:09","13:45","หลัก"),("C644","08:39","12:50","สำรอง"),("C640","11:32","16:03","สำรอง"),("C456","13:01","17:01","สำรอง")],"16 ธ.ค. 15:05 (C396)","ตรง: เปิด 16:15 จีน = 15:15 ไทย"),
]
r=HR+1
for name,o,d,tdate,bdate,cn,th,trains,job,match in legs:
    ws.cell(row=r,column=1,value=name).font=bo
    ws.merge_cells(start_row=r,start_column=1,end_row=r,end_column=len(heads))
    for cc in range(1,len(heads)+1): ws.cell(row=r,column=cc).fill=grey
    r+=1
    for t,dep,arr,role in trains:
        vals=[t,role,o[0],o[1],d[0],d[1],tdate,dep,arr,bdate,cn,th,(cond396 if d[0]=="Kunming" else (cond2 if o[0]!="Kunming" and (d[0]=="Shangri-La" or o[0]=="Shangri-La") else cond1)),job if role=="หลัก" else "—",match if role=="หลัก" else "—",""]
        for j,v in enumerate(vals,1):
            c=ws.cell(row=r,column=j,value=v); c.font=bl; c.border=bd; c.alignment=Alignment(vertical="top",wrap_text=True)
        if role=="หลัก": ws.cell(row=r,column=1).font=bo
        r+=1
r+=1
ws.cell(row=r,column=1,value="ผลทดสอบจริงวันที่ 6 ธ.ค. 2026").font=bo; r+=1
tests=[
 ("C86 คุนหมิง→ลี่เจียง วันที่ 20 ธ.ค. ชั้น 1","เปิด 13:30 น. จองสำเร็จ ได้ออเดอร์ที่ยังไม่จ่าย (10D, 10F ตู้ 9 คนละ 303 หยวน) ขอ A/C แต่ระบบจัดเป็น D/F; เวลาเลือกเที่ยวถึงได้คิว ~11.9 วิ"),
 ("C396 ลี่เจียง→คุนหมิง วันที่ 20 ธ.ค. ชั้น 1 (ออก 09:09)","เปิด 15:15 น. ไทย (16:15 จีน) จองสำเร็จ ได้ออเดอร์ที่ยังไม่จ่าย ตู้ 8 ที่นั่ง 10A, 10C (ได้ A+C ตามที่ขอ) ใบละ 303 หยวน; พบตั๋ว ~4.9 วิหลังเปิด (ยิง 20 ครั้ง); เซิร์ฟเวอร์ช้า: submitOrderRequest 9.5 วิ, checkOrderInfo 8.9 วิ, confirm 4.4 วิ; pick→confirm เสร็จ ~27.8 วิ; waitTime -100 ไม่มี orderId แต่ออเดอร์มีจริง"),
 ("C88 แชงกรีล่า→ลี่เจียง วันที่ 20 ธ.ค. ชั้น 1 (ออก 17:25)","เปิด 14:00 น. ไทย (15:00 จีน) จองสำเร็จ ได้ออเดอร์ที่ยังไม่จ่าย ตู้ 9 ที่นั่ง 10D, 10F ใบละ 111 หยวน รวม 222 หยวน; ขอ A/C แต่ระบบจัดเป็น D/F เหมือน C86; ชั้น 1 เหลือเพียง 2 ที่นั่ง"),
]
for a,b in tests:
    ws.cell(row=r,column=1,value=a).font=bl; ws.cell(row=r,column=3,value=b).font=bl
    ws.merge_cells(start_row=r,start_column=1,end_row=r,end_column=2); ws.merge_cells(start_row=r,start_column=3,end_row=r,end_column=len(heads))
    ws.cell(row=r,column=3).alignment=Alignment(wrap_text=True,vertical="top"); ws.row_dimensions[r].height=30; r+=1
r+=1
ws.cell(row=r,column=1,value="เปรียบเทียบเวลา 3 รอบจริง (วินาที)").font=bo; r+=1
cmp=[("C86 (13:30)","pick→คิว ~11.9; ช่วงปกติแต่ละสเต็ป 3-5","ได้ D/F"),
 ("C88 (14:00)","pick→คิว ~10.1; submitOrderRequest spike 6.0","ได้ D/F"),
 ("C396 (15:15)","pick→ยืนยัน ~27.8; submit 9.5, initDc 3.0, checkOrderInfo 8.9, confirm 4.4 (เซิร์ฟเวอร์โหลดหนักหลังเปิดขาย)","ได้ A/C")]
for a,b,c2 in cmp:
    ws.cell(row=r,column=1,value=a).font=bl; ws.cell(row=r,column=3,value=b+" | "+c2).font=bl
    ws.merge_cells(start_row=r,start_column=1,end_row=r,end_column=2); ws.merge_cells(start_row=r,start_column=3,end_row=r,end_column=len(heads))
    ws.cell(row=r,column=3).alignment=Alignment(wrap_text=True,vertical="top"); ws.row_dimensions[r].height=30; r+=1
widths=[10,9,16,12,16,12,14,12,12,16,13,13,42,24,32,18]
for i,w in enumerate(widths,1): ws.column_dimensions[chr(64+i)].width=w
ws.row_dimensions[HR].height=36; ws.freeze_panes="B6"
wb.save("แผนจอง 12306 วันจริง ทริปยูนนาน.xlsx"); print("ok")
