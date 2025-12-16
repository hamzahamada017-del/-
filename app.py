from flask import Flask, request, send_file
import requests
from io import BytesIO
from PIL import Image, ImageDraw, ImageFont

app = Flask('name')

# رابط الـ API الأساسي
fadai = "https://freefire.samsedrain.com.np/api/v1/profileboard/"
API_KEY = "xHAMZA"

@app.route('/xProFiLe', methods=['GET'])
def get_profile_image_tiny():
    try:
        uid = request.args.get('uid')
        key = request.args.get('KEY')
        region = request.args.get('region', 'me')

        if not uid or key != API_KEY:
            return 'Error => Unauthorized!', 403

        # 1. جلب بيانات اللاعب من الـ API بالمنطقة المحددة
        info_url = f"https://info-ob49.vercel.app/api/account/?uid={uid}&region={region}"
        response = requests.get(info_url)
        data = response.json()
        basic = data.get("basicInfo", {})
        
        # 2. طلب صورة البروفايل الأصلية
        profile_params = {
            'password': 'K180726733',
            'name': basic.get("nickname", "Player"),
            'level': int(basic.get("level", 1)),
            'banner': basic.get("bannerId", 901000000),
            'avatar': basic.get("profileInfo", {}).get("avatarId") or 102000000
        }
        img_res = requests.get(fadai, params=profile_params)
        original_img = Image.open(BytesIO(img_res.content)).convert("RGBA")
        
        # 3. تجهيز اللوحة النهائية (توسيع الارتفاع للنص السفلية)
        TINY_WIDTH, TINY_HEIGHT = 280, 95 
        final_img = Image.new('RGBA', (TINY_WIDTH, TINY_HEIGHT), (0, 0, 0, 255))
        
        # وضع الصورة في الأعلى
        original_img.thumbnail((TINY_WIDTH, 60), Image.Resampling.LANCZOS)
        final_img.paste(original_img, (0, 0), original_img)

        # 4. إضافة نص التوقيع بخط Oswald الجديد
        draw = ImageDraw.Draw(final_img)
        
        try:
            # استخدام اسم ملف الخط اللي حملته بالظبط
            font_path = "Oswald-VariableFont_wght.ttf" #
            font = ImageFont.truetype(font_path, 16) 
        except:
            font = ImageFont.load_default()

        # تنسيق النص بمسافات بسيطة لزيادة الفخامة
        text = "B Y   B N X   H A M Z A"
        
        # حساب التمركز
        bbox = draw.textbbox((0, 0), text, font=font)
        text_width = bbox[2] - bbox[0]
        text_x = (TINY_WIDTH - text_width) // 2
        text_y = 66 # مكان النص في المساحة السوداء

        # رسم النص بلون أبيض ناصع مع "تألق" خفيف
        draw.text((text_x, text_y), text, fill=(255, 255, 255), font=font)

        # 5. تصدير الصورة النهائية
        final_img = final_img.convert("RGB")
        output = BytesIO()
        final_img.save(output, format='PNG', quality=100)
        output.seek(0)
        
        return send_file(output, mimetype='image/png')

    except Exception as e:
        return f"Error: {str(e)}", 500

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
    