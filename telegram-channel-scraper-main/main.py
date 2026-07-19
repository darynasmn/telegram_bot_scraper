from telethon import TelegramClient
from telethon import errors
import pandas as pd

api_id = 21006619
api_hash = '7e8832ea0b53941b13b49ce9aeeec568'

client = TelegramClient('anon', api_id, api_hash)

async def main():
    data= []
    data_comments=[]

    me = await client._get_entity_from_string("fivekusd")
    print(me.id)
    
    async for message in client.iter_messages(entity=me,limit=10000):
        data.append([message.id, message.text,message.date,message.reactions])
              
    df = pd.DataFrame(data, columns=['ID', 'MESSAGE','DATE','REACTIONS']) # creates a new dataframe
    
    df.to_csv('F:\\VS code files\\course_work\\fivekusd.csv', encoding='utf-8') # save to a CSV file
    df_comments = pd.DataFrame(data, columns=['ID', 'MESSAGE','DATE','REACTIONS']) # creates a new dataframe
    for el in df.iloc[:,0].values:

        try:
         async for comment in client.iter_messages(entity=me, reply_to=int(el),limit=10):
            data_comments.append([comment.id,el,comment.text,comment.sender_id,comment.date,comment.reactions])      
            print(el)
        except errors.rpcerrorlist.MsgIdInvalidError:
            print('exception ***************')
            

    df_comments = pd.DataFrame(data_comments, columns=['ID','MAIN MESSAGE ID','MESSAGE','Sender ID' ,'DATE','REACTIONS'])

    df_comments.to_csv('F:\\VS code files\\course_work\\fivekusd_comments.csv', encoding='utf-8') # save to a CSV file


with client:
    client.loop.run_until_complete(main())

