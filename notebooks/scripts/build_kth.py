"""Regenerate KTH institutional series from the archived exports."""
import argparse
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
KTH = 'Kungl. Tekniska högskolan'
SERIES = {
    'matricula': ('2026-11-17-d74bc908d596_119.csv','CURSO','ALUMNOS_REGISTRADOS',2015,2024),
    'hst': ('2026-11-25-79de48c865dd_34.csv','CURSO','HST_OFICIAL',2015,2024),
    'pdi': ('2026-11-17-238e14591591_58.csv','AÑO','PDI_TOTAL_PERSONAS',2020,2024),
    'movilidad_entrante': ('2026-11-17-da9f01df918d_61.csv','CURSO','MOVILIDAD_ENTRANTE',2020,2024),
    'movilidad_saliente': ('2026-11-17-d40cfca88ce7_63.csv','CURSO','MOVILIDAD_SALIENTE',2020,2024),
    'doctorandos': ('2026-11-17-ba00f22d3bce_46.csv','SEMESTRE','DOCTORANDOS_HT',2020,2024),
    'doctorados': ('2026-11-17-f7dba5d3e7c1_141.csv','AÑO','TITULOS_DOCTORADO',2020,2024),
    'financiacion_investigacion': ('2026-11-17-1a8187dee837_20.csv','AÑO','INGRESOS_INVESTIGACION_KSEK',2020,2024),
}
POSTS = {
    'Verksamhetens kostnader':'GASTO_TOTAL', 'Personalkostnader':'GASTO_PERSONAL',
    'Lokalkostnader':'GASTO_INSTALACIONES','Övriga driftskostnader':'OTROS_GASTOS_OPERATIVOS',
    'Finansiella kostnader':'GASTOS_FINANCIEROS','Avskrivningar och nedskrivningar':'AMORTIZACIONES',
    'Verksamhetens intäkter':'INGRESOS_TOTALES',
}
def require(ok, message):
    if not ok: raise ValueError(message)

def check(df, key, expected):
    require(not df.isna().any().any(), f'{key}: valores ausentes')
    require(not df[key].duplicated().any(), f'{key}: duplicados')
    require(set(df[key]) == set(expected), f'{key}: periodos inesperados o incompletos')

def build(raw, out):
    tables = {}
    fx = pd.read_csv(raw/'tipos_cambio.csv', encoding='utf-8-sig')
    check(fx,'AÑO',range(2015,2026))
    require(fx.SEK_POR_EUR.gt(0).all(),'Cambio no positivo')
    tables['tipos_cambio.csv'] = fx.sort_values('AÑO')
    for name,(file,key,value,start,end) in SERIES.items():
        d = pd.read_csv(raw/file, sep=';', encoding='utf-8-sig', dtype=str, keep_default_na=False)
        d = d[d['Lärosäte'].eq(KTH)].copy()
        for col in d.columns.difference(['Tidsperiod','Lärosäte','Värde']):
            d = d[d[col].str.strip().isin(['','Total','Totala värdet'])]
        period = d.Tidsperiod.str.replace(r'^="(.*)"$',r'\1',regex=True)
        if key=='CURSO':
            period = period.str.replace('/','-',regex=False)
            expected = [f'{y}-{(y+1)%100:02d}' for y in range(start,end+1)]
        elif key=='SEMESTRE': expected = [f'HT{y}' for y in range(start,end+1)]
        else: period = pd.to_numeric(period,errors='raise').astype(int); expected = range(start,end+1)
        vals = pd.to_numeric(d['Värde'].str.replace(',','.',regex=False),errors='raise').astype(float)
        require(vals.ge(0).all(),f'{name}: valor negativo')
        if name not in ('hst','financiacion_investigacion'): require(vals.mod(1).eq(0).all(),f'{name}: recuento no entero')
        frame = pd.DataFrame({'UNIVERSIDAD':'KTH',key:period,value:vals}).sort_values(key)
        check(frame,key,expected)
        if name=='financiacion_investigacion':
            frame = frame.merge(fx,on='AÑO',validate='one_to_one')
            frame['INGRESOS_INVESTIGACION_EUR']=frame[value]*1000/frame.SEK_POR_EUR
        tables[f'kth_{name}.csv']=frame
    d = pd.read_excel(raw/'resultatrakning.xlsx',sheet_name='Sheet 1')
    d=d[d['Lärosäte'].eq(KTH)&d['År'].between(2015,2025)&d.Post.isin(POSTS)].copy()
    require(not d.duplicated(['År','Post']).any(),'Economía: partidas duplicadas')
    d=d.pivot(index='År',columns='Post',values='Totalt').rename(columns=POSTS).reset_index().rename(columns={'År':'AÑO'})
    d=d[['AÑO',*POSTS.values()]].rename(columns={p:p+'_KSEK' for p in POSTS.values()})
    d.insert(1,'UNIVERSIDAD','KTH'); check(d,'AÑO',range(2015,2026))
    parts=[p+'_KSEK' for p in POSTS.values() if p not in ('GASTO_TOTAL','INGRESOS_TOTALES')]
    require((d.GASTO_TOTAL_KSEK-d[parts].sum(axis=1)).abs().le(1).all(),'Economía: descuadre superior a 1 KSEK')
    d=d.merge(fx,on='AÑO',validate='one_to_one')
    for p in POSTS.values(): d[p+'_EUR']=d[p+'_KSEK']*1000/d.SEK_POR_EUR
    d['GASTO_NO_FINANCIERO_EUR']=d.GASTO_TOTAL_EUR-d.GASTOS_FINANCIEROS_EUR
    tables['kth_economia_anual.csv']=d
    out.mkdir(parents=True,exist_ok=True)
    for name,frame in tables.items(): frame.to_csv(out/name,index=False,encoding='utf-8-sig',float_format='%.6f')
    return tables

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--raw',type=Path,default=ROOT/'data/raw/kth')
    parser.add_argument('--out',type=Path,default=ROOT/'data/processed/kth')
    args=parser.parse_args(); tables=build(args.raw,args.out)
    print(f'{len(tables)} CSV generados en {args.out}')
