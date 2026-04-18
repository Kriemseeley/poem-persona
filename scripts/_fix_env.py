import os

cookie_str = "ASP.NET_SessionId=1vbezz4souf1qi3cgzqvh5xn; codeyz=5fa7afbbf8227d3d; gsw2017user=7828375%7c6A5471B38CFFFF27880E4F7E9679CF7A2cf90348%7c2000%2f1%2f1%7c2000%2f1%2f1; ticketStr=202509593%7cgQG88DwAAAAAAAAAAS5odHRwOi8vd2VpeGluLnFxLmNvbS9xLzAyRWNyaVFJbGVkN2kxNHc2OXhHMWkAAgQgueFpAwQAjScA; wxopenid=oVc5H0qZHcZjjqeJcayGEyyjxKT4; login=true"

# read existing elements
try:
    with open("d:/poem_select_mbti/.env", "rb") as f:
        content = f.read()
    try:
        text = content.decode("utf-16le").replace("\x00", "")
    except:
        text = content.decode("utf-8", errors="ignore").replace("\x00", "")
except FileNotFoundError:
    text = ""
    
lines = text.splitlines()
clean_lines = [line.strip() for line in lines if line.strip() and not line.startswith("GUSHIWEN_COOKIE")]
clean_lines.append(f'GUSHIWEN_COOKIE="{cookie_str}"')

with open("d:/poem_select_mbti/.env", "w", encoding="utf-8") as f:
    f.write("\n".join(clean_lines))
print("Fixed .env successfully")
