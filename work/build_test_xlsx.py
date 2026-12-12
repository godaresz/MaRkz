from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter as L

F="Arial"
wb=Workbook()
hdr_fill=PatternFill("solid",fgColor="1F3864"); hdr_font=Font(name=F,bold=True,color="FFFFFF",size=10)
blue=Font(name=F,color="0000FF",size=10); blk=Font(name=F,size=10); bold=Font(name=F,bold=True,size=10)
thin=Side(style="thin",color="BFBFBF"); bd=Border(left=thin,right=thin,top=thin,bottom=thin)
good=PatternFill("solid",fgColor="E2EFDA"); warn=PatternFill("solid",fgColor="FCE4D6")

sets=[
 ("ชุด1 เว็บ-v3-v5","ชุด 1: 10 รอบ เว็บ / v3 / v5 (C441 ชั้น 1, DRY)",["เว็บ","API v3","API v5"],
  [[6219,15488,18014],[7044,3745,2758],[9910,4198,3514],[7998,4281,6135],[7064,4249,2809],[None,4111,4710],[6273,4330,2782],[6086,4754,3964],[5676,4822,3241],[8632,4137,3073]],
  {1:"เซิร์ฟเวอร์ค้าง: v3 initDc 7.0 วิ/submit 5.5 วิ, v5 initDc 10.4 วิ + checkOrderInfo 6.4 วิ",4:"v5 getPassengerDTOs ค้าง 3.3 วิ",6:"เว็บ: ตารางไม่โหลด ไม่ได้วัด"}),
 ("ชุด2 เว็บ-v3-v5-v6","ชุด 2: 5 รอบ เว็บ / v3 / v5 / v6 (C441 ชั้น 1, DRY)",["เว็บ","API v3","API v5","API v6"],
  [[5755,3513,5455,10579],[5490,3915,5729,4479],[7216,4842,8374,4011],[5620,4007,5224,3289],[8653,3529,13654,4664]],
  {1:"v6: ครั้งแรกใช้ไม่ได้ (7.6 วิ รายชื่อยังดึงไม่เสร็จก่อนเลือกเที่ยว) วัดซ้ำได้ 10.6 วิ เพราะ checkOrderInfo ค้าง 8.4 วิ",3:"v5 checkOrderInfo ค้าง 6.2 วิ",5:"v5 submit 5.4 วิ + checkOrderInfo 5.3 วิ"}),
 ("ชุด3 เว็บ-v3-v6","ชุด 3: 10 รอบ เว็บ / v3 / v6 (C441 ชั้น 1, DRY)",["เว็บ","API v3","API v6"],
  [[5984,4052,6917],[6519,4841,9457],[4669,5291,2932],[6655,5659,4326],[7373,7789,2842],[6885,3437,3552],[6027,3478,3973],[6059,None,4194],[7576,4765,4296],[7884,5114,3757]],
  {1:"v6 submit 1.8 วิ + initDc 2.9 วิ",2:"v6 checkOrderInfo ค้าง 6.0 วิ",5:"v3 getPassengerDTOs ค้าง 4.5 วิ",8:"v3 ค้างที่ checkOrderInfo เกิน 30 วิ ไม่จบ (v3 ไม่มี timeout)"}),
 ("ชุด4 เว็บ-v3-v6-v7","ชุด 4: 10 รอบ เว็บ / v3 / v6 / v7 (C441 ชั้น 1, DRY)",["เว็บ","API v3","API v6","API v7"],
  [[10889,4089,4853,3832],[7505,4114,7498,8502],[9829,5264,3948,4051],[8157,3916,5405,4620],[8530,3528,18967,10276],[7947,11042,8972,12443],[12803,5929,4240,3702],[10378,7047,5887,6382],[7068,4272,5354,5695],[10439,11585,4191,5279]],
  {2:"v6 checkOrderInfo 4.7 วิ, v7 checkOrderInfo 6.0 วิ",5:"v6 submit 5.3 + checkOrderInfo 9.8 วิ; v7 checkOrderInfo 5.7 วิ",6:"v3 getPassengerDTOs 6.6 วิ; v6 checkOrderInfo 6.3 วิ; v7 submit 6.0 + checkOrderInfo 4.1 วิ",10:"v3 initDc 4.9 + getPassengerDTOs 4.7 วิ"}),
 ("ชุด5 เว็บ-v3-v8","ชุด 5: 10 รอบ เว็บ / v3 / v8 (C441 ชั้น 1, DRY)",["เว็บ","API v3","API v8"],
  [[9638,4912,5898],[8389,6392,6968],[8268,4420,3271],[5602,5321,3319],[6328,7011,4458],[8416,5346,2851],[5043,5850,4324],[5574,3897,3637],[7159,4799,3316],[13923,4868,2771]],
  {1:"รอบแรกสุดซ้อนกับ v3 จึงวัดใหม่; v8 submit 2.9 วิ",2:"v8 initDc ค้าง 4.6 วิ"}),
]

# data sheets
ref={}
for name,title,methods,rows,notes in sets:
    ws=wb.create_sheet(name)
    ws["A1"]=title; ws["A1"].font=Font(name=F,bold=True,size=12)
    ws["A2"]="ค่าในตาราง = มิลลิวินาที จากเลือกเที่ยวถึงได้คิว (เว็บ: คลิกจองถึงตรวจออเดอร์/ขอคิวเสร็จ); ช่องว่าง = ไม่มีค่า"; ws["A2"].font=Font(name=F,italic=True,size=9)
    heads=["รอบ"]+methods+["หมายเหตุ"]
    for i,h in enumerate(heads,1):
        c=ws.cell(row=4,column=i,value=h); c.font=hdr_font; c.fill=hdr_fill; c.alignment=Alignment(horizontal="center",vertical="center",wrap_text=True); c.border=bd
    for r,row in enumerate(rows,1):
        rr=4+r
        ws.cell(row=rr,column=1,value=r).font=blk
        for j,v in enumerate(row):
            c=ws.cell(row=rr,column=2+j,value=v); c.font=blue; c.number_format="#,##0"; c.border=bd
        n=ws.cell(row=rr,column=2+len(methods),value=notes.get(r,"")); n.font=blk; n.alignment=Alignment(wrap_text=True,vertical="top")
        ws.cell(row=rr,column=1).border=bd
    first=5; last=4+len(rows)
    stats=[("มัธยฐาน (วิ)","MEDIAN({r})/1000"),("เฉลี่ย (วิ)","AVERAGE({r})/1000"),("เร็วสุด (วิ)","MIN({r})/1000"),("ช้าสุด (วิ)","MAX({r})/1000"),("จำนวนรอบที่มีค่า","COUNT({r})")]
    for k,(lab,f) in enumerate(stats):
        rr=last+2+k
        ws.cell(row=rr,column=1,value=lab).font=bold
        for j in range(len(methods)):
            col=L(2+j); rng=f"{col}{first}:{col}{last}"
            c=ws.cell(row=rr,column=2+j,value="="+f.format(r=rng)); c.font=blk; c.number_format="0.0" if k<4 else "0"; c.fill=good; c.border=bd
        ref.setdefault(name,{})[lab]=rr
    ws.column_dimensions["A"].width=20
    for j in range(len(methods)): ws.column_dimensions[L(2+j)].width=13
    ws.column_dimensions[L(2+len(methods))].width=70
    ws.freeze_panes="B5"
    ref[name]["methods"]=methods; ref[name]["title"]=title

# v8 chk column on ΤΕ set 5? add small table
w5=wb["ชุด5 เว็บ-v3-v8"]
base=22
w5.cell(row=base,column=1,value="เวลา checkOrderInfo ของ v8 ต่อรอบ (มิลลิวินาที)").font=bold
for i,v in enumerate([1288,667,1110,673,1388,677,1714,660,670,674],1):
    w5.cell(row=base+1,column=i,value=i).font=bold
    c=w5.cell(row=base+2,column=i,value=v); c.font=blue; c.number_format="#,##0"
w5.cell(row=base+3,column=1,value="มัธยฐาน (วิ)").font=bold
c=w5.cell(row=base+3,column=2,value=f"=MEDIAN(A{base+2}:J{base+2})/1000"); c.number_format="0.00"; c.font=blk
w5.cell(row=base+4,column=1,value="v8 ไม่ดึงรายชื่อซ้อนกับการตรวจ ทุกรอบเซิร์ฟเวอร์รับรายชื่อที่เก็บไว้ (validated by server)").font=Font(name=F,italic=True,size=9)

# checkOrderInfo stall sheet
ws=wb.create_sheet("checkOrderInfo ค้าง")
ws["A1"]="รอบที่ checkOrderInfo ใช้เวลานาน (ยิงล่วงหน้าพร้อมดึงรายชื่อใหม่)"; ws["A1"].font=Font(name=F,bold=True,size=12)
hh=["ชุด","รอบ","เวอร์ชัน","checkOrderInfo (มิลลิวินาที)","โหมด"]
for i,h in enumerate(hh,1):
    c=ws.cell(row=3,column=i,value=h); c.font=hdr_font; c.fill=hdr_fill; c.border=bd; c.alignment=Alignment(horizontal="center",wrap_text=True)
data=[("ชุด1",6,"v5",6433,"ยิงล่วงหน้าซ้อนกับดึงรายชื่อ"),("ชุด2",3,"v5",6222,"ยิงล่วงหน้าซ้อน"),("ชุด2",5,"v5",5275,"ยิงล่วงหน้าซ้อน"),("ชุด2",1,"v6",8429,"ยิงล่วงหน้าซ้อน"),
 ("ชุด3",2,"v6",6043,"ยิงล่วงหน้าซ้อน"),("ชุด4",2,"v6",4710,"ยิงล่วงหน้าซ้อน"),("ชุด4",5,"v6",9823,"ยิงล่วงหน้าซ้อน"),("ชุด4",6,"v6",6346,"ยิงล่วงหน้าซ้อน"),
 ("ชุด4",2,"v7",5992,"ยิงล่วงหน้าซ้อน"),("ชุด4",5,"v7",5680,"ยิงล่วงหน้าซ้อน"),("ชุด4",6,"v7",4096,"ยิงล่วงหน้าซ้อน"),
 ("ชุด5","1–10","v8 (ทุกรอบ)",1714,"ไม่ซ้อน: ค่าสูงสุดจาก 10 รอบ (ต่ำสุด 660)"),("ชุด1–5","ทุกรอบ","v3 (ทุกรอบ)",1429,"ยิงหลังดึงรายชื่อเสร็จ: ค่าสูงสุดที่เห็น ปกติ 0.6–0.8 วิ")]
for r,row in enumerate(data,4):
    for j,v in enumerate(row,1):
        c=ws.cell(row=r,column=j,value=v); c.font=blue if j==4 else blk; c.border=bd
        if j==4: c.number_format="#,##0"
ws.column_dimensions["A"].width=10; ws.column_dimensions["B"].width=8; ws.column_dimensions["C"].width=14; ws.column_dimensions["D"].width=26; ws.column_dimensions["E"].width=58

# summary
s=wb.active; s.title="สรุป"
s["A1"]="สรุปผลทดสอบความเร็วจอง 12306 วันที่ 6 ธ.ค. 2026 (เที่ยว C441 ลี่เจียง→แชงกรีล่า วันที่ 19 ธ.ค. ชั้น 1 แบบ DRY ไม่สร้างออเดอร์)"; s["A1"].font=Font(name=F,bold=True,size=12)
s["A2"]="เวลาจากเลือกเที่ยวถึงได้คิว (วินาที) ค่าทั้งหมดดึงจากแท็บแต่ละชุดด้วยสูตร"; s["A2"].font=Font(name=F,italic=True,size=9)
hh=["ชุด","วิธี","มัธยฐาน","เฉลี่ย","เร็วสุด","ช้าสุด","จำนวนรอบ"]
for i,h in enumerate(hh,1):
    c=s.cell(row=4,column=i,value=h); c.font=hdr_font; c.fill=hdr_fill; c.border=bd; c.alignment=Alignment(horizontal="center")
r=5
for name,title,methods,rows,notes in sets:
    for j,m in enumerate(methods):
        col=L(2+j)
        s.cell(row=r,column=1,value=name.split(" ")[0]).font=blk
        s.cell(row=r,column=2,value=m).font=blk
        for k,lab in enumerate(["มัธยฐาน (วิ)","เฉลี่ย (วิ)","เร็วสุด (วิ)","ช้าสุด (วิ)","จำนวนรอบที่มีค่า"]):
            c=s.cell(row=r,column=3+k,value=f"='{name}'!{col}{ref[name][lab]}"); c.font=blk; c.border=bd
            c.number_format="0.0" if k<4 else "0"
        for cc in (1,2): s.cell(row=r,column=cc).border=bd
        r+=1
r+=1
s.cell(row=r,column=1,value="ข้อสรุปหลัก").font=bold; r+=1
pts=["1. เว็บช้าที่สุดทุกชุด (มัธยฐาน 5.8–9.2 วิ) API เร็วกว่าราว 2–4 วิ",
"2. ชุด 5: v8 เร็วสุด (มัธยฐาน 3.5 วิ) ชนะ v3 ใน 8 จาก 10 รอบ และชนะเว็บทุกรอบ",
"3. v5/v6/v7 ยิง checkOrderInfo ล่วงหน้าพร้อมดึงรายชื่อใหม่ แล้วค้าง 4–10 วิบ่อย (ดูแท็บ checkOrderInfo ค้าง) v8 เอาการซ้อนกันออกแล้ว ขั้นนี้ใช้ 0.66–1.7 วิทุกรอบ",
"4. v3 ไม่มี timeout: ชุด 3 รอบ 8 ค้างเกิน 30 วิ (ขั้น checkOrderInfo) v6/v7/v8 มีตัดเวลาและตรวจออเดอร์ค้างก่อนลองใหม่",
"5. เซิร์ฟเวอร์ 12306 ผันผวนช่วงสาย–บ่าย (ค้าง 4–10 วิที่ submit/initDc/getPassengerDTOs) ตัวเลขช่วงนี้สูงกว่าตอนปกติ (v3 ปกติ ~3.7 วิ)"]
for t in pts:
    c=s.cell(row=r,column=1,value=t); c.font=blk; s.merge_cells(start_row=r,start_column=1,end_row=r,end_column=7); c.alignment=Alignment(wrap_text=True,vertical="top"); s.row_dimensions[r].height=30; r+=1
s.column_dimensions["A"].width=10; s.column_dimensions["B"].width=14
for col in "CDEFG": s.column_dimensions[col].width=12

# notes
n=wb.create_sheet("หมายเหตุ")
lines=["หมายเหตุวิธีวัดและข้อจำกัด",
"• ทุกการทดสอบเป็น DRY: ไม่เรียกขั้นยืนยันการจอง ไม่จ่ายเงิน ไม่สร้างออเดอร์ ตรวจแล้วไม่มีออเดอร์ค้างหลังแต่ละชุด",
"• ช่วงก่อนหน้านี้ของวัน (ก่อนชุด 1: เปรียบเทียบ v3 กับเว็บ ทุกเที่ยว 2–4 รอบ, v4 และ v5 ที่ Team Dev ทำ) สรุปไว้เพียงมัธยฐาน: API v3 ราว 3.6–3.7 วิ เทียบเว็บ 5.8–6.9 วิ ในช่วงเซิร์ฟเวอร์ปกติ ไม่ได้เก็บรายรอบในไฟล์นี้",
"• เวลา API = จากเลือกเที่ยวได้ถึงตอบกลับ getQueueCount; เวลาเว็บ = จากคลิกปุ่มจองถึงได้ผลขอคิวรอบที่สอง (ไม่รวมเวลารอของผู้ทดสอบ)",
"• ตัวอย่างน้อย (5–10 รอบต่อชุด) และเซิร์ฟเวอร์ผันผวน ตัวเลขข้ามชุดไม่ควรเทียบตรงๆ ให้เทียบภายในชุดเดียวกัน",
"• v6 ในชุด 2–4 ทดสอบโดยรอรายชื่อผู้โดยสารเสร็จก่อนเริ่มเลือกเที่ยว (สูงสุด 6 วิ); v7 และ v8 ตั้งเวลาตั๋วออกเป็นอีก 5 วินาที เพื่อให้รายชื่อดึงทัน เหมือนวันจริงที่มีช่วงรอก่อนตั๋วออก",
"• สำเนาที่ใช้ทดสอบ v6 และ v7 ตัดขั้นยืนยันออก; v8 รอบทดสอบ DRY ไม่ถึงขั้นยืนยัน",
"• สถานะทดสอบจริง C86 วันที่ 20 ธ.ค. ชั้น 1 ด้วย v8 ตั้งเวลาไว้ 13:30 น. (เวลาไทย) ยังไม่มีผลในไฟล์นี้"]
for i,t in enumerate(lines,1):
    c=n.cell(row=i,column=1,value=t); c.font=bold if i==1 else blk; c.alignment=Alignment(wrap_text=True,vertical="top")
n.column_dimensions["A"].width=130
wb.save("ผลทดสอบความเร็ว 12306 วันที่ 6 ธค.xlsx")
print("saved")
