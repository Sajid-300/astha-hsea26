// Astha cyclone replay and 10-year rain-tank simulation.
// Run in any browser console (or Node 18+). Data: Open-Meteo Historical Weather API (ERA5 / ERA5-Land reanalysis).
const base='https://archive-api.open-meteo.com/v1/archive?latitude=22.30&longitude=91.78&timezone=Asia%2FDhaka';
const ev={Remal:['2024-05-25','2024-05-29'],Hamoon:['2023-10-23','2023-10-27'],Mocha:['2023-05-12','2023-05-16'],Sitrang:['2022-10-23','2022-10-27']};
// Design inputs (Sustainability Metrics report): 1,701 kWp of PV (1,430 MWh/yr against a design-year GHI of 1,770 kWh/m2,
// so 0.475 kWh per kWp per kWh/m2 of GHI), shelter essential load 197 kW mean, battery 16.9 MWh delivered,
// turbines parked from Signal III, catchment 2,282 m2 x 0.9 runoff, 22,883 people, 229 m3/day hygiene from the
// 300 m3 rain tank and 114 m3/day drinking from the 350 m3 reserve.
const kWp=1701,f=0.475,load=197,cap=16900,roof=2282,rc=0.9,pop=22883,hyg=229,drk=114;
(async()=>{
const o={};
for (const [k,[a,b]] of Object.entries(ev)) o[k]=await fetch(base+`&start_date=${a}&end_date=${b}&hourly=shortwave_radiation,precipitation,wind_speed_100m,wind_gusts_10m`).then(r=>r.json());
o.daily=await fetch(base+'&start_date=2015-01-01&end_date=2024-12-31&daily=precipitation_sum,shortwave_radiation_sum').then(r=>r.json());
const R={};
for (const k of Object.keys(ev)){
 const h=o[k].hourly, n=h.time.length;
 let ig=0; for(let i=0;i<n;i++) if(h.wind_gusts_10m[i]>h.wind_gusts_10m[ig]) ig=i;
 const a=Math.max(0,ig-24), b=Math.min(n,a+72);          // shelter full from 24 h before the peak gust, for 72 h
 let E=cap,minE=cap,pv=0,rain=0,tank=300,short=0;
 for(let i=a;i<b;i++){
  const p=kWp*h.shortwave_radiation[i]/1000*f; pv+=p; E=Math.min(cap,E-load+p); minE=Math.min(minE,E);
  tank+=h.precipitation[i]/1000*roof*rc; rain+=h.precipitation[i];
  const u=hyg/24; if(tank>=u) tank-=u; else {short+=u-tank; tank=0;}
 }
 const hrs=b-a, Lpd=((hyg*hrs/24-short)+drk*hrs/24)*1000/pop/(hrs/24);
 R[k]={peak_gust_ms:h.wind_gusts_10m[ig]/3.6,pv72_kwh:pv,rain72_mm:rain,soc_min:minE/cap,soc_end:E/cap,water_L_per_person_day:Lpd};
}
const d=o.daily.daily; let t=300,sup=0,P=0;
for(let i=0;i<d.time.length;i++){const p=d.precipitation_sum[i]||0; P+=p; t=Math.min(300,t+p/1000*roof*rc); const u=Math.min(68.6,t); t-=u; sup+=u;}
R.tank={rain_mm_yr:P/10,supplied_m3_yr:sup/10,share_of_25056:sup/10/25056};
console.log(JSON.stringify(R,null,1));
})();
