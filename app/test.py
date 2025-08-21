import utils.db_tool as dt

recommend_str_list = ['<recommend>','推薦']
answer = '哇～您對眼睛的保養真的很重視呢！對於保養眼睛，我可以推薦您使用我們的「藍光濾鏡眼鏡」，這款眼鏡可以有效過濾掉數位產品所產生的有害藍光，減輕眼睛的疲勞，同時保護視力健康。您平常使用數位產品的時間多嗎？'
if any(answer in r for r in recommend_str_list):
    print(f"recommend in answer")
else:
    print("Noops")

a = len([r for r in recommend_str_list if r in answer])
print(a)


datas = dt.query_embedding(answer)
print(f'product data: {datas.head(1)}')
print(datas.info())
title = ''
link = ''
if len(datas) > 0:
    title = datas[2][0]
    link = datas[3][0]
print(f"title: {title}, link: {link}")