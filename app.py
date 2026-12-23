import datetime as dt
import io
import pandas as pd
import streamlit as st
import plotly.graph_objects as go
import yfinance as yf

st.set_page_config(page_title='Stock Swing Analyzer', layout='wide')
st.title('Stock Swing Analyzer')
st.caption('Historical local maxima and minima • daily OHLC • percentage and weekly swing rates')

@st.cache_data(ttl=900)
def fetch(ticker,start,end,n):
    return yf.Ticker(ticker).history(start=start-dt.timedelta(days=n*4+14),end=min(end+dt.timedelta(days=n*4+15),dt.date.today()+dt.timedelta(days=1)),auto_adjust=False)

def swings(df,start,end,n):
    rows=[]
    for i in range(n,len(df)-n):
        day=df.index[i].date()
        if not start<=day<=end: continue
        w=df.iloc[i-n:i+n+1]
        for kind,col,fn in [('Maximum','High','max'),('Minimum','Low','min')]:
            price=float(df[col].iloc[i])
            if price!=getattr(w[col],fn)(): continue
            prev=next((r for r in reversed(rows) if r['Type']!=kind and r['Date']<day),None)
            days=(day-prev['Date']).days if prev else None
            change=100*(price/prev['Price']-1) if prev else None
            rows.append({'Date':day,'Type':kind,'Price':price,'Days':days,'Change %':change,'Weekly %':change*7/days if days else None})
    return pd.DataFrame(rows)

with st.sidebar:
    ticker=st.text_input('Ticker','CRDO').strip().upper()
    start=st.date_input('Start date',dt.date(2025,8,1))
    end=st.date_input('End date',dt.date.today())
    n=st.slider('Trading sessions on each side',2,50,5)
    mode=st.radio('Percentage labels',['Change %','Weekly %'])
    axis=st.radio('Horizontal spacing',['Equal turning-point spacing','Actual calendar dates'])
    show_daily=st.checkbox('Show daily close (calendar axis only)')
    upload=st.file_uploader('Optional CSV: Date, High, Low, Close',type='csv')
    refresh=st.button('Refresh market data')
if refresh: fetch.clear()
if start>end or not ticker: st.error('Enter a ticker and valid date range.'); st.stop()
try:
    if upload:
        df=pd.read_csv(upload,parse_dates=['Date']).set_index('Date')
    else:
        df=fetch(ticker,start,end,n)
    df=df.sort_index().dropna(subset=['High','Low','Close'])
    df=df[~df.index.duplicated(keep='last')]
    if not upload and len(df) and df.index[-1].date()==dt.date.today(): df=df.iloc[:-1]
    period=df[(df.index.date>=start)&(df.index.date<=end)]
    if period.empty: raise ValueError('No prices in selected period.')
except Exception as e:
    st.error(f'Could not load data: {e}. Try another ticker or upload a CSV.'); st.stop()
a=swings(df,start,end,n)
peak=period.High.cummax(); dd=(period.Low/peak-1)*100
c=st.columns(4)
c[0].metric('Period high',f'{period.High.max():,.2f}')
c[1].metric('Period low',f'{period.Low.min():,.2f}')
c[2].metric('High-to-low drawdown*',f'{dd.min():.2f}%')
c[3].metric('Confirmed extrema',len(a))
st.caption('*Daily high-to-low drawdown estimate; intraday ordering is unknown. Recent unconfirmed extrema are excluded. Yahoo data may differ from broker data.')
if a.empty: st.warning('No confirmed extrema. Extend the dates or reduce the window.'); st.stop()
calendar=axis=='Actual calendar dates'
x=a.Date.tolist() if calendar else list(range(len(a)))
fig=go.Figure()
if show_daily and calendar: fig.add_scatter(x=period.index,y=period.Close,name='Daily close',line=dict(color='lightgray',width=1))
fig.add_scatter(x=x,y=a.Price,mode='lines',line=dict(color='#64748b',width=2),name='Swing line',hoverinfo='skip')
for kind,color,pos in [('Maximum','#16a34a','top center'),('Minimum','#dc2626','bottom center')]:
    mask=a.Type==kind
    sub=a[mask]
    fig.add_scatter(x=[x[i] for i in sub.index],y=sub.Price,mode='markers+text',marker=dict(color=color,size=8),text=[f'{v:+.1f}%' if pd.notna(v) else '' for v in sub[mode]],textposition=pos,textfont=dict(color=color,size=12),name=kind,customdata=sub[['Date','Days','Change %','Weekly %']].astype(str).values,hovertemplate='%{customdata[0]}<br>Price: %{y:.2f}<br>Days: %{customdata[1]}<br>Change: %{customdata[2]}%<br>Weekly: %{customdata[3]}%<extra></extra>')
if not calendar:
    fig.update_xaxes(tickmode='array',tickvals=x,ticktext=[str(d) for d in a.Date],tickangle=-65)
fig.update_layout(title=f'{ticker} | {start} to {end}',height=720,yaxis_title='Price (native currency)',margin=dict(t=70,b=110),hovermode='closest')
st.plotly_chart(fig,use_container_width=True)
st.caption('Percentages compare with the preceding opposite-type extremum within the selected period. Weekly rate = total change × 7 / calendar days. Five-session extrema require five later sessions to confirm.')
st.dataframe(a.style.format({'Price':'{:.2f}','Change %':'{:+.2f}','Weekly %':'{:+.2f}','Days':'{:.0f}'},na_rep='—'),use_container_width=True)
buf=io.BytesIO()
with pd.ExcelWriter(buf,engine='openpyxl') as writer:
    a.to_excel(writer,index=False,sheet_name='Turning points')
    period.reset_index().assign(**{period.index.name or 'index':period.index.strftime('%Y-%m-%d')}).to_excel(writer,index=False,sheet_name='Daily prices')
st.download_button('Download Excel data',buf.getvalue(),f'{ticker}_swings.xlsx')
st.download_button('Download interactive HTML chart',fig.to_html(include_plotlyjs=True),f'{ticker}_chart.html',mime='text/html')
st.download_button('Download CSV',a.to_csv(index=False),f'{ticker}_swings.csv')
