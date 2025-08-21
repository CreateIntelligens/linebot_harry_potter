import os
import sys
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '../')))
from dotenv import load_dotenv
import opencc
import re
from linebot import LineBotApi, WebhookHandler
from linebot.models import MessageEvent, TextMessage, TextSendMessage, FollowEvent, StickerMessage, JoinEvent
import pandas as pd
# import openai_tool as ot
import utils.db_tool as dt
import datetime
import pytz
import requests
import json
from logger import get_logger

logger = get_logger()

load_dotenv()
tenant = os.environ.get("TENANT")


handler = WebhookHandler(os.environ.get("CHANNEL_SECRET"))
line_bot_api = LineBotApi(os.environ.get("CHANNEL_ACCESS_TOKEN"))

def get_room(event):
    return event.source.user_id


def get_msg(event):
    # print(event)
    return event.message.text.strip()

def to_tw(msg):
    converter = opencc.OpenCC('s2twp.json')
    return converter.convert(msg)

def reply_text(event, *messages, **kwargs):
    user_id = event.source.user_id
    user_type = event.source.type
    user_message = event.message.text
    msg_type = event.message.type
    print(f"user_type:{user_type}, user_id: {user_id}, message: {user_message}, msg_type: {msg_type}")
    
    # 過濾空訊息，確保不發送空內容
    filtered_messages = []
    for message in messages:
        if message and str(message).strip():  # 確保訊息不為空且不是只有空白
            filtered_messages.append(message)
        else:
            print(f"Warning: Empty message detected for user {user_id}")
    
    # 如果所有訊息都是空的，提供預設訊息
    if not filtered_messages:
        filtered_messages = ["很抱歉，系統暫時無法回應您的問題。請稍後再試。"]
        print(f"Error: All messages were empty, using fallback message for user {user_id}")
    
    sendMessage = [TextSendMessage(text=str(message), **kwargs)
                  for message in filtered_messages]
    
    try:
        line_bot_api.reply_message(
            event.reply_token,
            messages=sendMessage,
        )
        print(f"Successfully sent message to user {user_id}")
    except Exception as e:
        print(f"Error sending message to LINE API: {e}")
        raise e
    pid = None
    embedding = dt.embedding(tenant=tenant, function_name='push_text', data=f"{user_message}:{messages}")['embedding']
    data = {
            'lineid': user_id, 
            'input_text': user_message, 
            'output_text': messages, 
            'send_method': 'reply',
            'sendby_chatgpt': 'true',
            'promote_product': pid,
            'embedding': embedding
    }
    save_line_conversion_to_db(data)

def push_text(to, message):
    # print(f"push text event: {event}")
    try:
        line_bot_api.push_message(
            to, 
            TextSendMessage(text=message)
        )
        pid = None
        embedding = dt.embedding(tenant=tenant, function_name='push_text', data=f"{message}")['embedding']
        data = {
                'lineid': to, 
                'input_text': None, 
                'output_text': message, 
                'send_method': 'push',
                'sendby_chatgpt': 'true',
                'promote_product': pid,
                'embedding': embedding
        }
        save_line_conversion_to_db(data)
    except Exception as e:
        print(e)

def save_line_conversion_to_db(save_data):
    # pid = None
    # embedding = ot.get_embeddings(f"{qa_df['output_text']}")
    data = {
            'lineid': save_data['lineid'], 
            'input_text': save_data['input_text'], 
            'output_text': save_data['output_text'], 
            'send_method': save_data['send_method'],
            'sendby_chatgpt': save_data['sendby_chatgpt'],
            'promote_product': save_data['promote_product'],
            'embedding': save_data['embedding']
            # 'num_tokens': save_data['num_tokens'] 
            }
    df = pd.DataFrame([data])
    dt.save2sql(df=df, table_name='qa_history')

def get_line_user(line_user_id):
    """
    response:
    {
        "displayName": "LINE taro",
        "userId": "U4af4980629...",
        "language": "en",
        "pictureUrl": "https://obs.line-apps.com/...",
        "statusMessage": "Hello, LINE!"
    }
    """
    profile = None
    line_user_re = re.compile(r'^U[0-9a-f]{32}$')
    try:
        if line_user_re.match(line_user_id):
            profile = line_bot_api.get_profile(line_user_id)
            print(f"line user type: {type(profile)}")
            print(profile.display_name)
            print(profile.user_id)
            print(profile.picture_url)
            print(profile.status_message)
        # #-- add user_type to profile
        # if user_type is not None:
        #     profile.user_type = user_type
    except:
        print(f"ERR, get line user: {profile}, line user id: {line_user_id}")
    return profile.__dict__

def get_harry_potter_answer(question):
    """
    從 qa_bank 資料庫中查詢哈利波特問題的答案
    """
    if not isinstance(question, str) or not question.strip():
        logger.warning("Invalid question for Harry Potter Q&A")
        return None

    try:
        answer_df = dt.query_embedding(question)
        if not answer_df.empty and answer_df.iloc[0, 0] is not None:
            answer = str(answer_df.iloc[0, 0])
            logger.info(f"Found Harry Potter answer for '{question}': {answer}")
            return answer
        else:
            logger.info(f"No Harry Potter answer found for '{question}'")
            return None
    except Exception as e:
        logger.error(f"Error querying Harry Potter answer for '{question}': {e}")
        return None

def gen_recommend_answer(answer, product_list):
    pass

def get_last_push_message(line_user_id):
    '''
    取得上次push的message 
    '''
    sql = f'''
select * from qa_history where lineid = '{line_user_id}' order by id desc limit 1
'''
    # if type == push -> return
    df = dt.sql_select_execute(sql)
    if len(df) > 0:
        result = df.iloc[0]
        result_type = result.get('send_method')
        if result_type == 'push':
            result_text = result.get('output_text') if result.get('output_text') is not None else None
            return result_text
        else:
            return None
    else:
        return None

def get_user_conversion_list(line_user_id, last_n=5):
    '''
    取得user conversion message 
    '''
    sql = f'''
select * from qa_history where lineid = '{line_user_id}' order by id desc limit {last_n}
'''
    df = dt.sql_select_execute(sql)
    print(f"conversion size: {len(df)}")
    conversion = []
    if len(df) > 0:
        for idx, row in df.iterrows():
            # print(f"idx: {idx}, row: {row}")
            tz = pytz.timezone('Asia/Taipei')
            ts = row.get('timestamp')
            ts = ts.tz_localize('UTC') # because tz is None
            ts = ts.tz_convert('Asia/Taipei')
            # print(f"timestamp: {ts}, type: {type(ts)}, adjust tz: { ts.tz_convert('Asia/Taipei')}, tz: {ts}")
            data = {
                'line_user_id': line_user_id,
                'input_text': row.get('input_text') if row.get('input_text') is not None else None,
                'output_text': row.get('output_text') if row.get('output_text') is not None else None,
                'timestamp': ts
            }
            conversion.append(data)    
        return conversion
    else:
        return None
    
def before_reply_display_loading_animation(line_user_id, loading_seconds=5):
    api_url = 'https://api.line.me/v2/bot/chat/loading/start'
    headers = {
        'Authorization': 'Bearer ' + os.environ.get("CHANNEL_ACCESS_TOKEN"),
        'Content-Type': 'application/json'
    }
    data = {
        "chatId": line_user_id,
        "loadingSeconds": loading_seconds
    }
    response = requests.post(api_url, headers=headers, data=json.dumps(data))
    logger.info(f"display loading animation... {loading_seconds} seconds... response: {response.text}, user_id: {line_user_id}")