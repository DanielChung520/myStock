import pandas as pd
import requests
from io import StringIO
from datetime import datetime

def getStkNO(mode):
    url = f"https://isin.twse.com.tw/isin/C_public.jsp?strMode={mode}"
    r = requests.get(url)
    r.encoding = "big5"
    df = pd.read_html(StringIO(r.text))[0]

    # 处理资料集


    df.columns = ["StkNo", "ISINCode", "goMarketDate", "Type", "industry", "CFICode", "Remark"]

    df = df[df["CFICode"] == 'ESVUFR']

    # 查找新增的记录

    if mode == "2":
        df = df[df["Type"] == "上市"]
        endString = ".TW"
    elif mode == "4" :
        df = df[df["Type"] == "上櫃"]
        endString  = ".TWO"
    elif mode == "5" :
        df = df[df["Type"] == "興櫃"]
        endString  = ".TWO"

    df["no"] = df['StkNo'].apply(lambda x: x[:4] )
    df["sno"]=df['StkNo'].apply(lambda x: x[:4] + endString)
    df["name"]=df['StkNo'].apply(lambda x: x[5:])
    print(df)
    return df
# 覆盖原档

def getStkList():
    df = pd.read_csv("Data/stkNO.csv")
    # df = df[df["CFICode"] == 'ESVUFR']
    return df
def getIndustry(ticker):
    df = pd.read_csv("Data/stkNO.csv")
    ticker = int(ticker)
    df = df[df["no"] == ticker]
    return df["industry"].values[0]
def checkStkNO(stkNo):
    df = getStkList()
    stkNo = int(stkNo)
    if stkNo in df["no"].values:
       stock = df[df["no"] == stkNo][['name','sno']].values
       name = stock[0][0]
       code = stock[0][1]
       print(f"股票名稱: {name}, 股票代號: {code}")
       return True,code,name
    else:
        print("股票不存在")
        return False,None,None

def info(no='',sno='',info="son"):
    df = getStkList()
    try:
        if no != '':
            return df[(df['no'] == int(no))][f'{info}'].values[0]
        else:
            return df[(df['sno'] == sno)][f'{info}'].values[0]

    except Exception as e:
        print(f"Error:找不到{no}的信息, {e}")




def checkTxnDate(date,type=None):

    def get_status(date):
       year = date.year - 1911
       week = date.weekday()  # 星期一 = 0
       try:
         df = pd.read_csv(f"Data/holidaySchedule_{year}.csv",parse_dates=["Date"])

         if week in (5,6 ) or date in df["Date"].values:
             status = "停市或休市"
             return False, status
         else:
             status = "正常交易"
             return True, status

       except Exception as e:
           status = "休市日誌不存在,請到twse.com.tw查詢..."
           return False,status
    """
    :param date:
    :param type: 前一個交易日 = pre, 後一個交易日 = next, 檢查是否交易日期 None
    :return:
    """

    if type == "previous":
        for i in range(1,8):
            date = date - pd.Timedelta(days=i)
            status = get_status(date)
            if (status[0]):
               break
            else:
                continue
        return date
    elif type == "next":
        for i in range(1, 8):
            date =  date  + pd.Timedelta(days=i)
            status = get_status(date)
            if (status[0]):
               break

        return date
    else:
        status =  get_status(date)
        return status

