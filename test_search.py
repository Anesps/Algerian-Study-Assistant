from googleapiclient.discovery import build

API_KEY = "PASTE_YOUR_API_KEY_HERE"
CX = "PASTE_YOUR_CX_HERE"

def test_search():
    try:
        service = build("customsearch", "v1", developerKey=API_KEY)
        # We use a very simple, guaranteed-to-exist keyword
        res = service.cse().list(q="اختبار الرياضيات", cx=CX, num=3).execute()
        
        items = res.get('items', [])
        if not items:
            print("🟢 API connected successfully, but returned ZERO results. (Check your CX site settings).")
        else:
            print("🟢 SUCCESS! Found results:")
            for item in items:
                print(f"- {item['title']} ({item['link']})")
                
    except Exception as e:
        print(f"🔴 ERROR: {e}")

test_search()