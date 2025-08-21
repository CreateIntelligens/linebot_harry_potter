import datetime
import os
# import pandas as pd
# from utils.db_tool import save2sql, upsert_ukey
from typing import Annotated
from fastapi import FastAPI, Request, HTTPException, Security, Depends, Form, Response
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from linebot import LineBotApi, WebhookHandler
from linebot.exceptions import InvalidSignatureError
from linebot.models import MessageEvent, TextMessage, TextSendMessage, FollowEvent, StickerMessage, JoinEvent, ImageSendMessage
import uvicorn
from dotenv import load_dotenv
import json
from pydantic import BaseModel
from typing import Optional

# import utils.db_tool as dt
from utils import line_tool
# import utils.user as user
import json
# from apscheduler.schedulers.background import BackgroundScheduler
# import cronjobs.weather_dataset as wd
# import cronjobs.holiday_dataset as hd
# import urllib.parse
# import cronjobs.cwa_warning as cwa
# from utils.openai_tool import OpenAiChat
# from models.line_models import Source, Message, Event
# import utils.ans_strategy as ans
from utils.conversation_manager import ConversationManager
import traceback
from logger import get_logger
from utils.harry_potter_persona import get_harry_potter_prompt
from utils.harry_potter_responses import get_harry_busy_response
from utils.groq_tool import GroqChat
from utils.sorting_hat import sorting_hat_sessions
from fastapi.middleware.cors import CORSMiddleware

class Source(BaseModel):
    userId: str
    type: str
    groupId: Optional[str] = None

class Message(BaseModel):
    text: str
    type: str

class Event(BaseModel):
    source: Source
    message: Message

logger = get_logger()
load_dotenv()

# db_name = os.getenv("DB_NAME")
# db_url = os.getenv("DB_URL")
# db_user = os.getenv("DB_USER")
# db_pass = os.getenv("DB_PWD")
# db_port = os.getenv("DB_PORT")
# tenant = os.environ.get("TENANT")

# logger.info(f"** QA chatbot start on tenant: {tenant} **")
logger.info(f"** Harry Potter QA chatbot start **")

tags_metadata = [
    {
        "name": "Harry Potter QA",
        "description": "哈利波特問答",
    },
]


# openai_api_key = os.environ.get('OPENAI_API_KEY')
service_name = 'harry-potter-qa-srv'

app = FastAPI(
    title="Harry Potter QA Chatbot Documentation",
    description="by aicreate360 AI Team",
    openapi_tags=tags_metadata
)

# -------------------------------------------------
# CORS configuration
# -------------------------------------------------
origins = [
    "https://talk-demo.aitago.tw:3001",
    "https://devocr.aitago.tw",
    "http://localhost",
    "http://localhost:3000",
    "http://localhost:3001",
    "http://localhost:5173",
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

load_dotenv()

channel_secret = os.environ.get("CHANNEL_SECRET")
# line_bot_api = LineBotApi(os.environ.get("CHANNEL_ACCESS_TOKEN"))
handler = WebhookHandler(channel_secret)
# line_tool = LineTool()

#是否為維護狀態
ma_status = False

# db_conn_str = f"postgresql://{db_user}:{db_pass}@{db_url}:{db_port}/{db_name}"
# engine = create_engine(db_conn_str)
# engine = create_engine(f"postgresql://postgres:aicreate360@172.28.41.47:5432/aisales_demo") # .47
# conn = engine.connect()

# default_response = f"""
#    很抱歉，我無法回答您的問題
# """
# open_ai_chat = OpenAiChat(default_response_message=default_response)
# line_tool = LineTool()

# max_gpt_times=5

conversions = {}

# sched = BackgroundScheduler()
security = HTTPBearer()

def get_current_user(token: HTTPAuthorizationCredentials = Security(security)):
    if token:
        logger.info(f"token: {token}")
        if token.credentials == os.environ.get("AUTH_TOKEN"):
            logger.info("credentials ok!!")
            return {"user": "authenticated_user"}
        else:
            raise HTTPException(status_code=403, detail="Invalid authentication credentials")
    else:
        raise HTTPException(status_code=401, detail="Unauthorized")


@app.on_event("startup")
async def startup():
    logger.info("Harry Potter QA chatbot startup")
    # sched.start()
    # for job in sched.get_jobs():
    #     logger.info(f"name: %s, trigger: %s, next run time: %s" % (job.name, job.trigger, job.next_run_time))
    

@app.get("/check-status")
async def root():
    # for job in sched.get_jobs():
    #     logger.info(f"name: %s, trigger: %s, next run time: %s" % (job.name, job.trigger, job.next_run_time))
    return {"Alive": True}

@app.post('/webhook', tags=["Webhook"])
async def webhook(request: Request):
    """LINE Bot webhook callback
    Args:
        request (Request): Request Object.
    Raises:
        HTTPException: Invalid Signature Error
    Returns:
        str: OK
    """
    # get X-Line-Signature header value
    # 這個部分是要從header取得Line特有的參數或簽名參數，需要和Line官方比對，有誤就會報錯
    signature = request.headers['X-Line-Signature']

    # get request body as text
    body = await request.body()
    logger.info(f"body: {body}")

    # - 參考https://developers.line.biz/en/docs/messaging-api/receiving-messages/#verifying-signatures
    # hash = hmac.new(channel_secret.encode('utf-8'), 
    #                 body.encode('utf-8'),
    #                 hashlib.sha256
    #                 ).digest()
    # my_signature = base64.b64encode(hash)
    # if my_signature != signature:
    #     logger.info(f"signature varified ERROR: ({my_signature} != {signature})")

    # handle webhook body
    try:
        handler.handle(body.decode(), signature)

    except InvalidSignatureError:
        raise HTTPException(status_code=400, detail="Missing Parameters")
    return "OK"

@handler.add(MessageEvent, message=TextMessage)
def handle_message(event):
    user_id = event.source.user_id
    user_type = event.source.type
    user_message = event.message.text
    source_group_id = event.source.group_id if hasattr(event.source, 'group_id') else None
    msg_type = event.message.type
    logger.info(f"event type: {type(event)}")
    logger.info(f"event: {event.__dict__}")
    logger.info(f"source group id: {source_group_id}")
    logger.info(f"user_type:{user_type}, user_id: {user_id}, message: {user_message}, msg_type: {msg_type}")
    try:
        save_user_profile(user_id)
    except Exception as e:
        logger.info(f"save user profile error: {e}")

    logger.info(f"ms status: {ma_status}")
    magic_word = "小美"
    # reply_messages = []
    if not user_message.startswith(magic_word) and source_group_id is not None: #智能客服被加到其他群
        logger.info(f'沒有呼叫{magic_word}......')
        return
    else:
        user_message = user_message.replace(magic_word, "").strip()
    if ma_status:
        message = "目前AI客服正在維護中，暫停服務，請耐心等候"
        logger.info(f"{message}")
        line_tool.reply_text(event, message)
    else:
        line_tool.before_reply_display_loading_animation(user_id)
        # 使用哈利波特人設與大型語言模型回答
        reply_messages = _get_ha_answer(user_id, user_message)
        
        # 提取回覆內容並發送
        if reply_messages and reply_messages[0].get('content'):
            line_tool.reply_text(event, reply_messages[0]['content'])
        else:
            # 如果沒有回覆或格式錯誤，使用預設回覆
            default_reply = get_harry_busy_response()
            line_tool.reply_text(event, default_reply)


@app.post('/custom_service', tags=["custom service"])
def custom_service(event: Event, user: dict = Depends(get_current_user)):
    s = datetime.datetime.now()
    # logger.info(f"user: {user}")
    logger.info(f"event type: {type(event)}")
    user_id = event.source.userId
    user_type = event.source.type
    user_message = event.message.text
    source_group_id = event.source.group_id if hasattr(event.source, 'group_id') else None
    msg_type = event.message.type
    
    # 檢查是否包含名片資料
    # card_data = event.message.card_data if event.message.card_data is not None else None
    
    logger.info(f"event: {event.__dict__}")
    logger.info(f"user_type:{user_type}, user_id: {user_id}, message: {user_message}, msg_type: {msg_type}")
    # logger.info(f"card_data: {card_data}")
    # logger.info(f"hasattr(event.message, 'card_data'): {hasattr(event.message, 'card_data')}")
    # logger.info(f"event.message.card_data: {getattr(event.message, 'card_data', None)}")
    # logger.info(f"card_data is not None: {card_data is not None}")
    
    #- if msg_type is not str, raise exception
    if msg_type != 'text':
        return Response(content=json.dumps({"status": "error", "message": "only text message is supported"}), media_type="application/json", status_code=400)

    message = None
    status = "ok"
    scode = 200
    try:
        save_user_profile(user_id)
    except Exception as e:
        logger.info(f"save user profile error: {e}")

    logger.info(f"ms status: {ma_status}")


    try:
        # 使用哈利波特人設回答
        message = _get_ha_answer(user_id, user_message)
        logger.info(f"message: {message}")
        # logger.info(f"question: {user_message}, answer: {message}")
    except Exception as e:
        message = f"error: {e}"
        status = "error"
        scode = 500
        logger.error(f"error: {e}, {traceback.format_exc()}")
    relpy_data = {
        "status": status,
        "message": message
    }

    return Response(content=json.dumps(relpy_data), media_type="application/json", status_code=scode)

@app.post('/custom_service/test', tags=["custom service"])
def custom_service(payload: Event, user: dict = Depends(get_current_user)):
    logger.info(f"event type: {type(payload)}")
    logger.info(f"user: {user}")
    text = payload.message.text
    return {"status": "ok", "text": text, "user": user}


# @scheduler.scheduled_job('interval', seconds=60)
def get_user_profile():
    '''
    定時重抓user profile，包含照片
    '''
    # logger.info(f'定時重抓user profile，包含照片@ {datetime.datetime.now()}')
    logger.info(f'定時重抓 user profile，包含照片@ {datetime.datetime.now()}')
    #- 先從DB取得user id
    sql = "select lineid from line_follower order by id desc"
    datas = conn.execute(sql).fetchall()
    #- 利用line bot sdk get_profile(user_id) 取得個人資料
    if len(datas) > 0:
        df = pd.DataFrame(datas)
        id_list = df["lineid"].to_list()
        for line_id in id_list:
            save_user_profile(line_id)
                
def save_user_profile(line_id):
    '''
    取得line user profile，並記錄到資料庫中
    '''
    user_profile = line_tool.get_line_user(line_id)
    if user_profile is not None:
        logger.info(f"line user: {user_profile}")
        df = pd.DataFrame(columns=["lineid", "picture_url", "display_name", "status_message", "language"])
        line_user_dict = {
            "lineid": line_id,
            "picture_url": user_profile.get('picture_url'),
            "display_name": user_profile.get('display_name'), 
            "status_message": user_profile.get('display_name'), 
            "language": user_profile.get('language')            }
        logger.info(f"line user: {line_user_dict}")
        # df2 = df.append(line_user_dict, ignore_index=True)
        df2 = pd.concat([df, pd.DataFrame([line_user_dict])], ignore_index=True)
        user.save_user(df2)


@app.get('/status', tags=["check status"])
def check_status():
    return {'status':'ok'}


def _get_ha_answer(user_id, user_message):
    """
    統一的答案獲取函數，模擬哈利波特的個性和語氣回答問題（使用GROQ API，支援對話記憶和分類帽功能）
    """
    reply_messages = []
    conversation_manager = ConversationManager()
    conversation_id = user_id
    conversation_manager.clean_expired_conversations()  # 清理過期對話
    
    # 檢查是否為分類帽相關對話
    user_message_lower = user_message.lower()
    
    # 首先檢查是否有活躍的分類帽會話
    logger.info(f"檢查用戶 {user_id} 是否有活躍的分類帽會話: {sorting_hat_sessions.is_active(user_id)}")
    
    if sorting_hat_sessions.is_active(user_id):
        logger.info(f"用戶 {user_id} 正在進行分類帽會話，收到回答: {user_message}")
        
        # 特殊處理：如果用戶在活躍會話中說"開始分類"，直接返回當前問題
        if "開始分類" in user_message:
            logger.info(f"用戶 {user_id} 在活躍會話中說開始分類，返回當前問題")
            current_question = sorting_hat_sessions.get_current_question(user_id)
            if current_question:
                text_answer = current_question
            else:
                text_answer = "🎩 「抱歉，分類帽出現了問題...請稍後再試。」"
        else:
            # 處理分類帽答案
            is_completed, sorting_response = sorting_hat_sessions.process_answer(user_id, user_message)
            
            if is_completed:
                logger.info(f"用戶 {user_id} 完成分類帽分類")
                # 分類完成，加上哈利的評論
                harry_comment = "\n\n太棒了！歡迎來到霍格華茲！我記得我第一次被分類帽分類時也很緊張呢。你一定會在你的學院裡交到很多好朋友的！"
                text_answer = sorting_response + harry_comment
            else:
                # 繼續分類過程
                logger.info(f"用戶 {user_id} 繼續分類過程")
                text_answer = sorting_response
    
    # 檢查是否要開始分類帽會話
    elif any(keyword in user_message_lower for keyword in ['分類帽', '分類', '學院', '葛來分多', '雷文克勞', '赫夫帕夫', '史萊哲林', '霍格華茲分類']):
        logger.info(f"用戶 {user_id} 觸發分類帽功能，訊息: {user_message}")
        
        # 開始分類帽會話
        sorting_hat_sessions.start_session(user_id)
        logger.info(f"已為用戶 {user_id} 啟動分類帽會話，會話狀態: {sorting_hat_sessions.is_active(user_id)}")
        
        # 哈利的介紹 + 分類帽開始
        harry_intro = "哦！你想體驗分類帽嗎？太好了！我記得我第一次戴上分類帽時，它在我腦海裡說話，真的很神奇！讓我為你召喚分類帽...\n\n"
        
        from utils.sorting_hat import SortingHat
        sorting_hat = SortingHat()
        sorting_intro = sorting_hat.start_sorting()
        
        text_answer = harry_intro + sorting_intro
        
        # 如果用戶說"開始分類"，直接開始第一個問題
        if "開始分類" in user_message:
            logger.info(f"用戶 {user_id} 直接開始分類")
            first_question = sorting_hat_sessions.get_current_question(user_id)
            if first_question:
                logger.info(f"獲取到第一個問題，長度: {len(first_question)}")
                text_answer += "\n\n" + first_question
            else:
                logger.error(f"無法獲取第一個問題，會話狀態: {sorting_hat_sessions.is_active(user_id)}")
                # 嘗試重新初始化會話
                sorting_hat_sessions.start_session(user_id)
                first_question = sorting_hat_sessions.get_current_question(user_id)
                if first_question:
                    logger.info(f"重新初始化後獲取到問題")
                    text_answer += "\n\n" + first_question
                else:
                    logger.error(f"重新初始化後仍無法獲取問題")
                    text_answer += "\n\n🎩 「抱歉，分類帽出現了問題...請稍後再試。」"
        else:
            logger.info(f"用戶 {user_id} 觸發分類帽但未直接開始")
    
    else:
        # 正常的哈利波特對話
        try:
            logger.info(f"收到用戶問題: {user_message}")
            
            # 獲取對話歷史
            conversation_history = conversation_manager.get_conversation_history(conversation_id)
            logger.info(f"對話歷史記錄數量: {len(conversation_history)}")
            
            # 生成哈利波特系統提示
            harry_potter_system_prompt = get_harry_potter_prompt("")
            logger.info(f"生成的系統提示文本: {harry_potter_system_prompt[:200]}...")
            
            # 初始化GROQ客戶端（使用哈利波特風格的預設回應）
            groq_chat = GroqChat(default_response_message=get_harry_busy_response())
            
            # 如果有對話歷史，使用帶歷史的對話方式
            if conversation_history:
                # 構建完整的對話訊息列表
                messages = [{"role": "system", "content": harry_potter_system_prompt}]
                messages.extend(conversation_history)
                messages.append({"role": "user", "content": user_message})
                
                # 使用多訊息對話格式
                text_answer = groq_chat.gpt_chat_with_history(messages, max_tokens=2000)
            else:
                # 首次對話，使用系統提示
                text_answer = groq_chat.gpt_chat_with_system(harry_potter_system_prompt, user_message, max_tokens=2000)
            
            logger.info(f"哈利波特風格回答: {text_answer[:200]}...")
            
            # 儲存對話記錄
            conversation_manager.add_message(conversation_id, "user", user_message)
            conversation_manager.add_message(conversation_id, "assistant", text_answer)
            
        except Exception as e:
            logger.error(f"生成哈利波特風格回答時發生錯誤: {e}")
            from utils.harry_potter_responses import get_harry_api_error_response
            text_answer = get_harry_api_error_response()
    
    # 準備回覆訊息
    reply_text_message = {
        'type': 'text',
        'content': text_answer
    }
    reply_messages.append(reply_text_message)
    
    return reply_messages

# @app.post('/test/harry_potter', tags=["Test"])
# def test_harry_potter(message: str = Form(...), user: dict = Depends(get_current_user)):
#     """
#     測試哈利波特回答功能
#     """
#     try:
#         logger.info(f"測試哈利波特回答功能，問題: {message}")
#         reply_messages = _get_ha_answer("test_user", message)
#         return {
#             "status": "success",
#             "message": reply_messages[0]['content'] if reply_messages else "沒有回答"
#         }
#     except Exception as e:
#         logger.error(f"測試哈利波特回答功能時發生錯誤: {e}")
#         return {
#             "status": "error",
#             "message": f"發生錯誤: {str(e)}"
#         }

# @app.post('/test/cosmetics_agent', tags=["Test"])
# def test_cosmetics_agent(message: str = Form(...), user: dict = Depends(get_current_user)):
#     """
#     Test cosmetics manufacturing AI agent functionality
#     """
#     try:
#         logger.info(f"Testing cosmetics manufacturing AI agent functionality, question: {message}")
#         reply_messages = _get_apicta_answer("test_user", message)
#         return {
#             "status": "success",
#             "message": reply_messages[0]['content'] if reply_messages else "No response"
#         }
#     except Exception as e:
#         logger.error(f"Error occurred while testing cosmetics manufacturing AI agent functionality: {e}")
#         return {
#             "status": "error",
#             "message": f"Error occurred: {str(e)}"
#         }

# @app.get('/cosmetics_agent/status', tags=["Cosmetics Agent"])
# def get_cosmetics_agent_status(user: dict = Depends(get_current_user)):
#     """
#     獲取化妝品代工智能客服狀態
#     """
#     try:
#         from utils.cosmetics_conversation_manager import CosmeticsConversationManager
#         cosmetics_manager = CosmeticsConversationManager()
#         all_conversations = cosmetics_manager.get_all_conversations()
        
#         return {
#             "status": "success",
#             "active_conversations": len(all_conversations),
#             "conversations": all_conversations
#         }
#     except Exception as e:
#         logger.error(f"獲取化妝品代工智能客服狀態時發生錯誤: {e}")
#         return {
#             "status": "error",
#             "message": f"發生錯誤: {str(e)}"
#         }

# @app.post('/cosmetics_agent/reset/{user_id}', tags=["Cosmetics Agent"])
# def reset_cosmetics_conversation(user_id: str, user: dict = Depends(get_current_user)):
#     """
#     重置化妝品代工智能客服對話
#     """
#     try:
#         from utils.cosmetics_conversation_manager import CosmeticsConversationManager
#         cosmetics_manager = CosmeticsConversationManager()
#         cosmetics_manager.reset_conversation(user_id)
        
#         return {
#             "status": "success",
#             "message": f"已重置用戶 {user_id} 的對話"
#         }
#     except Exception as e:
#         logger.error(f"重置化妝品代工智能客服對話時發生錯誤: {e}")
#         return {
#             "status": "error",
#             "message": f"發生錯誤: {str(e)}"
#         }

# @app.post('/cosmetics_agent/business_card_data', tags=["Cosmetics Agent"])
# def receive_business_card_data(
#     user_id: str = Form(...),
#     name: str = Form(...),
#     email: str = Form(...),
#     company: str = Form(None),
#     phone: str = Form(None),
#     user: dict = Depends(get_current_user)
# ):
#     """
#     Receive business card data from scanning service
#     """
#     try:
#         logger.info(f"Receiving business card data for user {user_id}: {name}, {email}, {company}")
        
#         from utils.cosmetics_conversation_manager import CosmeticsConversationManager
#         cosmetics_manager = CosmeticsConversationManager()
        
#         # Prepare card data
#         card_data = {
#             "name": name,
#             "email": email,
#             "company": company,
#             "phone": phone,
#             "scanned_at": datetime.datetime.now().isoformat()
#         }
        
#         # Send data to conversation manager
#         response = cosmetics_manager.receive_business_card_data(user_id, card_data)
        
#         logger.info(f"Business card data processed successfully for user {user_id}")
        
#         return {
#             "status": "success",
#             "message": response,
#             "card_data": card_data
#         }
#     except Exception as e:
#         logger.error(f"Error receiving business card data: {e}")
#         return {
#             "status": "error",
#             "message": f"Error occurred: {str(e)}"
#         }

# @app.get('/cosmetics_agent/card_scan_status/{user_id}', tags=["Cosmetics Agent"])
# def get_card_scan_status(user_id: str, user: dict = Depends(get_current_user)):
#     """
#     Get business card scan status for a user
#     """
#     try:
#         from utils.cosmetics_conversation_manager import CosmeticsConversationManager
#         cosmetics_manager = CosmeticsConversationManager()
#         status = cosmetics_manager.get_card_scan_status(user_id)
        
#         return {
#             "status": "success",
#             "data": status
#         }
#     except Exception as e:
#         logger.error(f"Error getting card scan status: {e}")
#         return {
#             "status": "error",
#             "message": f"Error occurred: {str(e)}"
#         }

# @app.post('/cosmetics_agent/simulate_card_scan/{user_id}', tags=["Cosmetics Agent"])
# def simulate_business_card_scan(user_id: str, user: dict = Depends(get_current_user)):
#     """
#     Simulate business card scan for testing purposes
#     """
#     try:
#         logger.info(f"Simulating business card scan for user {user_id}")
        
#         from utils.cosmetics_conversation_manager import CosmeticsConversationManager
#         cosmetics_manager = CosmeticsConversationManager()
        
#         # Simulate card data
#         card_data = {
#             "name": "John Smith",
#             "email": "john.smith@example.com",
#             "company": "ABC Cosmetics Ltd.",
#             "phone": "+1-555-0123",
#             "scanned_at": datetime.datetime.now().isoformat()
#         }
        
#         # Send data to conversation manager
#         response = cosmetics_manager.receive_business_card_data(user_id, card_data)
        
#         logger.info(f"Simulated business card scan completed for user {user_id}")
        
#         return {
#             "status": "success",
#             "message": response,
#             "card_data": card_data
#         }
#     except Exception as e:
#         logger.error(f"Error simulating business card scan: {e}")
#         return {
#             "status": "error",
#             "message": f"Error occurred: {str(e)}"
#         }

if __name__ == "__main__":
    log_config = uvicorn.config.LOGGING_CONFIG
    uvicorn.run(
        'main:app', 
        host='0.0.0.0', 
        port=4999, 
        reload=False,
        workers=1,  # 修復分類帽會話問題：使用單一工作進程
        loop="uvloop",
        http="httptools",
        timeout_keep_alive=15,
        limit_concurrency=1000
        ) # , log_config='api.log'
