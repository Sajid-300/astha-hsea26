from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.chart import PieChart, BarChart, Reference
from openpyxl.chart.label import DataLabelList
F='Times New Roman'
HF=Font(name=F,bold=True,color='FFFFFF',size=11); HFILL=PatternFill('solid',fgColor='1F3B57')
INP=Font(name=F,color='0000FF',size=11); CAL=Font(name=F,color='000000',size=11); BOLD=Font(name=F,bold=True,size=11)
YEL=PatternFill('solid',fgColor='FFF2CC'); thin=Side(style='thin',color='BFBFBF'); BOX=Border(top=thin,bottom=thin,left=thin,right=thin)
wb=Workbook()
def sheet(title,heading,note,first=False):
    ws=wb.active if first else wb.create_sheet()
    ws.title=title
    ws['A1']=heading; ws['A1'].font=Font(name=F,bold=True,size=14)
    ws['A2']=note; ws['A2'].font=Font(name=F,italic=True,size=11,color='52514E')
    for i,h in enumerate(['Item','Value','Unit','Formula or source','In the documents'],1):
        c=ws.cell(row=4,column=i,value=h); c.font=HF; c.fill=HFILL; c.alignment=Alignment(vertical='center',wrap_text=True); c.border=BOX
    ws.column_dimensions['A'].width=46; ws.column_dimensions['B'].width=16; ws.column_dimensions['C'].width=12; ws.column_dimensions['D'].width=58; ws.column_dimensions['E'].width=24
    ws.freeze_panes='A5'; return ws
def rows(ws,data,start=5):
    r=start
    for it,val,unit,src,doc,fmt in data:
        ws.cell(row=r,column=1,value=it).font=BOLD if it.isupper() or it.startswith('TOTAL') else CAL
        c=ws.cell(row=r,column=2,value=val); isf=isinstance(val,str) and val.startswith('=')
        c.font=CAL if isf else INP; c.number_format=fmt or 'General'
        if isf and doc: c.fill=YEL
        ws.cell(row=r,column=3,value=unit).font=CAL; ws.cell(row=r,column=4,value=src).font=CAL; ws.cell(row=r,column=5,value=doc).font=CAL
        for j in range(1,6): ws.cell(row=r,column=j).border=BOX; ws.cell(row=r,column=j).alignment=Alignment(wrap_text=True,vertical='top')
        r+=1
    return r
N0='#,##0'; N1='#,##0.0'; N2='#,##0.00'; N3='0.000'; N4='0.0000'; P1='0.0%'
# ---------- Cost
ws=sheet('Capital cost','Capital cost build-up (Tk crore)','Blue = input from the Costing document (ASSUMED rates marked there). Black = formula. Yellow = result quoted in the documents.',True)
d=[('Concrete in place',181644,'m3','structural model quantity','',N0),
('Concrete rate',13000,'Tk/m3','ASSUMED','',N0),
('Concrete cost','=B5*B6/1e7','Tk crore','quantity x rate','236',N1),
('Reinforcement',20833,'t','structural model quantity','',N0),
('Rebar rate',102600,'Tk/t','Tk 85,500 market x 1.20','',N0),
('Rebar cost','=B8*B9/1e7','Tk crore','quantity x rate','214',N1),
('Pile boring',35378,'m','361 piles x 98 m','',N0),
('Pile rate',12000,'Tk/m','ASSUMED','',N0),
('Pile cost','=B11*B12/1e7','Tk crore','length x rate','42',N1),
('STRUCTURE SUBTOTAL','=B7+B10+B13','Tk crore','sum','492',N1),
('Floor area',1200000,'sq ft','architectural area','',N0),
('Facade, finishes, services rate',2200,'Tk/sq ft','non-structural share of Secretariat Tk 3,500/sq ft','',N0),
('Facade, finishes, services','=B15*B16/1e7','Tk crore','area x rate','265',N1),
('Solar 1,701 kWp',24,'Tk crore','canopies Tk 90,000/kWp, BIPV Tk 150,000/kWp','24',N1),
('Wind, 16 turbines','=16*100000*122/1e7','Tk crore','16 x USD 100,000 x Tk 122','20',N1),
('Battery 19.6 MWh','=19600*280*122/1e7','Tk crore','19,600 kWh x USD 280 x Tk 122','67',N1),
('Energy piles, biogas, compost, water, dampers, planting',20,'Tk crore','Costing','20',N1),
('Site works',10,'Tk crore','Costing','10',N1),
('Subtotal before contingency','=B14+B17+SUM(B18:B22)','Tk crore','sum','',N1),
('Preliminaries, contingency, fees (20%)','=0.2*B23','Tk crore','20%','180',N1),
('TOTAL CAPITAL COST','=B23+B24','Tk crore','sum','about 1,080',N1),
('Total in USD','=B25*1e7/122/1e6','USD million','Tk 122 per USD','about 88',N1),
('Cost per sq ft','=B25*1e7/B15','Tk/sq ft','total / floor area','about 8,960',N0),
('Structure per sq ft','=B14*1e7/B15','Tk/sq ft','structure / floor area','',N0),
('Secretariat building, for comparison',3500,'Tk/sq ft','BSS 2026','',N0),
('Astha / Secretariat','=B27/B29','x','ratio','',N2)]
end=rows(ws,d)
ws['G4']='Cost share'; ws['G4'].font=HF; ws['G4'].fill=HFILL; ws['H4']='Tk crore'; ws['H4'].font=HF; ws['H4'].fill=HFILL
parts=[('Concrete','=B7'),('Reinforcement','=B10'),('Piles','=B13'),('Facade, finishes, services','=B17'),('Solar and wind','=B18+B19'),('Battery','=B20'),('Other systems and site','=B21+B22'),('Prelims, contingency, fees','=B24')]
for i,(a,f) in enumerate(parts):
    ws.cell(row=5+i,column=7,value=a).font=CAL; c=ws.cell(row=5+i,column=8,value=f); c.font=CAL; c.number_format=N0
ws.column_dimensions['G'].width=28; ws.column_dimensions['H'].width=12
pc=PieChart(); pc.title='Where the money goes (Tk crore)'; pc.add_data(Reference(ws,min_col=8,min_row=4,max_row=12),titles_from_data=True); pc.set_categories(Reference(ws,min_col=7,min_row=5,max_row=12))
pc.dataLabels=DataLabelList(); pc.dataLabels.showPercent=True; pc.height=9; pc.width=14; ws.add_chart(pc,'G15')
# ---------- Quantities
ws=sheet('Quantity ratios','Material intensity check','Why the structure is heavy: the foundations. Floor area converted at 10.764 sq ft per m2.')
d=[('Floor area','=\'Capital cost\'!B15/10.764','m2','sq ft / 10.764','',N0),
('Concrete total','=\'Capital cost\'!B5','m3','','',N0),
('Foundation share of concrete',0.48,'','Costing: foundations 48% of concrete','48%',P1),
('Concrete per m2, whole building','=B6/B5','m3/m2','','',N2),
('Concrete per m2, above the foundations','=B6*(1-B7)/B5','m3/m2','','',N2),
('Steel per m2','=\'Capital cost\'!B8*1000/B5','kg/m2','','',N0),
('Steel per m3 of concrete','=\'Capital cost\'!B8*1000/B6','kg/m3','','',N0),
('Raft concrete','=140*140*0.3','m3','PLACEHOLDER','',N0)]
d=d[:-1]
end=rows(ws,d)
# ---------- Funding
ws=sheet('Funding','Funding model check (Tk crore)','All sources are proposed; none is secured. The flats price is what closes the gap.')
d=[('Total capital cost','=\'Capital cost\'!B25','Tk crore','Capital cost sheet','about 1,080',N1),
('Government shelter cost per place','=7.07e7/1000','Tk/person','Tk 7.07 crore for 1,000 people','70,700',N0),
('Shelter places',22883,'people','shelter capacity','22,883',N0),
('Shelter share','=B6*B7/1e7','Tk crore','places x cost per place','162',N1),
('Energy and resource systems','=SUM(\'Capital cost\'!B18:B21)','Tk crore','solar, wind, battery, other systems','130',N1),
('Mall area',164000,'sq ft','','',N0),
('Mall rent',150,'Tk/sq ft/month','ASSUMED','',N0),
('Mall rent per year','=B10*B11*12/1e7','Tk crore/yr','area x rent x 12','about 30',N1),
('Mall value at 8% yield','=B12/0.08','Tk crore','rent / yield','about 370',N0),
('Left for the flats','=B5-B8-B9-B13','Tk crore','total - shelter - energy - mall','',N1),
('Saleable flat area',874000,'sq ft','480 flats','',N0),
('Break-even flat price','=B14*1e7/B15','Tk/sq ft','gap / area','about 4,750',N0),
('Break-even if energy systems not financed separately','=(B14+B9)*1e7/B15','Tk/sq ft','','about 6,240',N0),
('Halishahar listing average',2576,'Tk/sq ft','propertyguide.com.bd','2,576',N0),
('Break-even / local average','=B16/B18','x','the main economic risk','',N2)]
end=rows(ws,d)
ws['G4']='Source'; ws['H4']='Tk crore'
for c in ('G4','H4'): ws[c].font=HF; ws[c].fill=HFILL
for i,(a,f) in enumerate([('Shelter (government)','=B8'),('Green and climate finance','=B9'),('Mall (loan or sale)','=B13'),('Flat sales','=B14')]):
    ws.cell(row=5+i,column=7,value=a).font=CAL; c=ws.cell(row=5+i,column=8,value=f); c.number_format=N0; c.font=CAL
ws.column_dimensions['G'].width=28
bc=BarChart(); bc.type='bar'; bc.title='Proposed funding (Tk crore)'; bc.add_data(Reference(ws,min_col=8,min_row=4,max_row=8),titles_from_data=True); bc.set_categories(Reference(ws,min_col=7,min_row=5,max_row=8)); bc.legend=None; bc.height=7; bc.width=14
bc.dataLabels=DataLabelList(); bc.dataLabels.showVal=True; ws.add_chart(bc,'G11')
# ---------- Running
ws=sheet('Running costs','Running costs and paybacks','Electricity at an assumed Tk 11 per kWh.')
d=[('Electricity tariff',11,'Tk/kWh','ASSUMED','',N0),
('Demand cut against the first scheme',1941,'MWh/yr','Sustainability Metrics','',N0),
('On-site generation, Astha',1723,'MWh/yr','1,676 sun and wind + 47 biogas','',N0),
('On-site generation, first scheme',1491,'MWh/yr','1,424 solar + 67 wind','',N0),
('Electricity saving','=(B6+B7-B8)*1000*B5/1e7','Tk crore/yr','(cut + extra generation) x tariff','about 2.4',N2),
('Solar and wind cost','=\'Capital cost\'!B18+\'Capital cost\'!B19','Tk crore','','44',N1),
('Solar and wind output',1676,'MWh/yr','','',N0),
('Simple payback, solar and wind','=B10/(B11*1000*B5/1e7)','years','cost / yearly value','about 24',N1),
('Battery cost per sheltered person','=\'Capital cost\'!B20*1e7/Funding!B7','Tk/person','battery / places','about 29,000',N0)]
rows(ws,d)
# ---------- Structure
ws=sheet('Structural checks','Hand checks of the ETABS R10 results','Each line can be checked with a calculator. ETABS values from the R10 Excel exports in this folder.')
d=[('Roof height',181,'m','','',N0),
('Wind sway at 0.7 W, service stiffness',271,'mm','ETABS service-sway run','',N0),
('Sway ratio','=B5*1000/B6','H/','H / sway','H/668',N0),
('Roof sway, cracked (DRIFT-WX)',364.43,'mm','R10 Story Max Over Avg','',N1),
('Sway ratio, cracked','=B5*1000/B8','H/','','H/496',N0),
('Tower wind shear at L12',68.21,'MN','R10 Story Forces, WX','',N2),
('Per tower','=B10/4','MN','/ 4','17.05',N2),
('Podium wind',28.0,'MN','','',N1),
('Total wind base shear','=B10+B12','MN','','96.2',N1),
('Static earthquake base shear',122.2,'MN','R10 Base Reactions','122.2',N1),
('Spectrum base shear',105.1,'MN','R10 Base Reactions','105.1',N1),
('Spectrum / static','=B15/B14','','BNBC minimum 0.85','0.86',N2),
('RSX scale factor in ETABS',4.49409,'','model','',N3),
('Unscaled factor g x I / R','=9.80665*1.5/7','','','',N4),
('Scale-up to 0.85 V','=B17/B18','x','','2.14',N2),
('ETABS RSX drift, worst point',0.002562,'','R10 Story Drifts','',N4),
('Design drift X (BNBC 2.5.9.4: drifts not scaled)','=B20/B19*5.5/1.5','','x Cd / I','0.0044',N4),
('Same, if the scale-up were kept','=B20*5.5/1.5','','check only','0.0094',N4),
('Drift limit, Occupancy IV',0.010,'','BNBC Table 6.2.21','0.010',N3),
('Debris mass',454,'kg','ASCE 7 Ch. 5','',N0),
('Debris speed',9.2,'m/s','','',N1),
('Stopping time',0.03,'s','','',N2),
('Average impact force','=B24*B25/B26/1000','kN','m v / t','139',N0),
('Peak force (half-sine)','=B27*PI()/2','kN','x pi / 2','220',N0),
('Junction leg length',7755,'mm','ETABS pier leg','',N0),
('Junction leg thickness',2000,'mm','C80','',N0),
('Concrete shear limit, upper','=0.75*0.83*SQRT(80)*B29*B30/1e6','MN','0.75 x 0.83 sqrt(fc) Acv','86',N1),
('Concrete shear limit, lower (shared piers)','=0.75*0.67*SQRT(80)*B29*B30/1e6','MN','0.75 x 0.67 sqrt(fc) Acv','70',N1),
('Steel plates alone, 2 x 25 mm S355','=0.9*0.6*355*2*25*B29/1e6','MN','0.9 x 0.6 fy As','74',N1),
('Most-loaded pile',17821,'kN','pile analysis','',N0),
('Ultimate pile capacity',45113,'kN','BNBC static method, ASSUMED soil','',N0),
('Use at FS 2.5','=B34/(B35/2.5)','','','98.8%',P1),
('Use at FS 2.0 after load tests','=B34/(B35/2.0)','','','79%',P1)]
end=rows(ws,d)
ws['G4']='Check'; ws['H4']='Demand / limit'
for c in ('G4','H4'): ws[c].font=HF; ws[c].fill=HFILL
ck=[('Wind sway (H/500)','=500/B7'),('Earthquake drift','=B21/B23'),('Spectrum base shear (min 0.85)','=0.85/B16'),('Most-loaded pile, FS 2.5','=B36')]
for i,(a,f) in enumerate(ck):
    ws.cell(row=5+i,column=7,value=a).font=CAL; c=ws.cell(row=5+i,column=8,value=f); c.number_format=P1; c.font=CAL
ws.column_dimensions['G'].width=34
bc=BarChart(); bc.type='bar'; bc.title='Utilisation (100% = at the limit)'; bc.add_data(Reference(ws,min_col=8,min_row=4,max_row=8),titles_from_data=True); bc.set_categories(Reference(ws,min_col=7,min_row=5,max_row=8)); bc.legend=None; bc.height=7; bc.width=15
bc.dataLabels=DataLabelList(); bc.dataLabels.showVal=True; ws.add_chart(bc,'G12')
# ---------- Shelter and energy
ws=sheet('Shelter and energy','Shelter, water and energy checks','')
d=[('Shelter floor, L02-L10',33444,'m2','plans','',N0),
('People',22883,'people','','22,883',N0),
('Floor per person','=B5/B6','m2','','1.46',N2),
('Government standard',1.272,'m2','1,272 m2 per 1,000 people','1.27',N3),
('Stored water, rain tank + drinking reserve',650,'m3','300 + 350','',N0),
('Water per person a day',15,'L','','15',N0),
('Days from storage','=B9*1000/(B6*B10)','days','','1.9',N2),
('Battery energy delivered',16900,'kWh','19.6 MWh installed','',N0),
('Essential load, mean',197,'kW','','',N0),
('Hours on battery alone','=B12/B13','h','','86',N0),
('Building demand',6001,'MWh/yr','','6,001',N0),
('Sun and wind',1676,'MWh/yr','','1,676',N0),
('Share from sun and wind','=B16/B15','','','27.9%',P1),
('Share with biogas','=(B16+47)/B15','','','28.7%',P1)]
rows(ws,d)

# ---------- Materials
ws=sheet('Material estimate','Structural material estimate and embodied carbon (A1-A3)','Quantities from the structural model; carbon factors as stated in Sustainability Metrics section 10.')
d=[('Piles: number',361,'nr','foundation plan','',N0),
('Pile diameter',1.5,'m','','',N2),
('Pile length',98,'m','','',N0),
('Pile concrete','=B5*PI()/4*B6^2*B7','m3','n x pi d2/4 x L','62,518',N0),
('Pile boring length','=B5*B7','m','n x L','35,378',N0),
('Piled raft concrete (C40)',25177,'m3','raft 5.0 m thick','25,177',N0),
('Frames, walls, slabs (C40-C60)',93949,'m3','ETABS model','93,949',N0),
('TOTAL CONCRETE','=B8+B10+B11','m3','sum','181,644',N0),
('Foundation share','=(B8+B10)/B12','','piles + raft','48%',P1),
('Rebar',20833,'t','ETABS model','20,833',N0),
('Rebar per m3 of concrete','=B14*1000/B12','kg/m3','','',N0),
('Factor C45 piles, ordinary mix',350,'kg CO2e/m3','','',N0),
('Factor C40 raft',330,'kg CO2e/m3','same low-heat slag mix in both cases','',N0),
('Factor frames, ordinary mix',376.55,'kg CO2e/m3','mix-weighted: C40 at 330, C50/C60 at 410','',N1),
('Slag reduction, 50% slag (piles)',0.55,'x','CEM III/A','',N2),
('Slag reduction, 30-35% slag (frames)',0.72,'x','','',N2),
('Rebar factor, ordinary',1.2,'t CO2e/t','','',N2),
('Piles, ordinary mix','=B8*B16/1000','t CO2e','','21,881',N0),
('Piles, design mix','=B22*B19','t CO2e','x 0.55','12,035',N0),
('Raft, both cases (50% slag)','=B10*B17*B19/1000','t CO2e','x 0.55, low-heat slag mix in both cases','4,570',N0),
('Frames, ordinary mix','=B11*B18/1000','t CO2e','','35,376',N0),
('Frames, design mix','=B25*B20','t CO2e','x 0.72','25,471',N0),
('Rebar, ordinary','=B14*B21','t CO2e','','24,999',N0),
('Rebar, scrap-based EAF','=24328','t CO2e','supplier EPD range','24,328',N0),
('TOTAL ORDINARY','=B22+B24+B25+B27','t CO2e','','86,827',N0),
('TOTAL DESIGN','=B23+B24+B26+B28','t CO2e','','66,403',N0),
('Saving','=1-B30/B29','','','24%',P1)]
end=rows(ws,d)
ws['G4']='Element'; ws['H4']='Ordinary'; ws['I4']='Design'
for c in ('G4','H4','I4'): ws[c].font=HF; ws[c].fill=HFILL
for i,(a,o,dn) in enumerate([('Piles','=B22','=B23'),('Raft','=B24','=B24'),('Frames, walls, slabs','=B25','=B26'),('Rebar','=B27','=B28')]):
    ws.cell(row=5+i,column=7,value=a).font=CAL
    for j,f in ((8,o),(9,dn)): c=ws.cell(row=5+i,column=j,value=f); c.number_format=N0; c.font=CAL
ws.column_dimensions['G'].width=22; ws.column_dimensions['H'].width=12; ws.column_dimensions['I'].width=12
bc=BarChart(); bc.title='Embodied carbon, t CO2e'; bc.add_data(Reference(ws,min_col=8,max_col=9,min_row=4,max_row=8),titles_from_data=True); bc.set_categories(Reference(ws,min_col=7,min_row=5,max_row=8)); bc.height=7.5; bc.width=15
ws.add_chart(bc,'G11')

for w in wb.worksheets:
    w.sheet_view.zoomScale=100
    for row in w.iter_rows():
        for c in row:
            if c.font and c.font.name!=F: c.font=Font(name=F,size=11,bold=c.font.bold,italic=c.font.italic,color=c.font.color)
wb.save('HSEA26-3N2AH3_Manual_Checks.xlsx'); print('ok')
