import discord
from discord.ext import commands
import json
import base64
import time
from flask import Flask, request
import threading
import logging

# লগিং বন্ধ করুন
logging.basicConfig(level=logging.INFO)

# কনফিগারেশন
BOT_TOKEN = "MTUxNzAzMzYyMTQ2OTQwMTI5OQ.Gr_jBM.SXjiLS_lhQtxR0-Q7-FBTIn3sRPHQGj8u1dwi4"  # আপনার নতুন টোকেন দিন
CLIENT_ID = "1517033621469401299"

# Discord বট সেটআপ
intents = discord.Intents.default()
intents.members = True
intents.message_content = True
bot = commands.Bot(command_prefix='!', intents=intents)

# Flask অ্যাপ
app = Flask(__name__)

@bot.event
async def on_ready():
    print(f'✅ বট {bot.user} লগ ইন করেছে!')
    print(f'✅ বটের ইউজার আইডি: {bot.user.id}')

@bot.command()
async def verify(ctx):
    """প্রথম ভেরিফিকেশন মেসেজ পাঠায় (এটা আর পরিবর্তন হবে না)"""
    
    try:
        # প্রথম এমবেড - শুধু Verify বাটন (এটা থাকবে)
        embed1 = discord.Embed(
            title="Verification Required",
            description="In order to get access to **Channel** you must click the button below.",
            color=0xFF0000
        )
        
        # প্রথম বাটন - Verify
        view1 = discord.ui.View()
        button1 = discord.ui.Button(
            label="Verify",
            style=discord.ButtonStyle.primary,
            custom_id=f"verify_btn_{ctx.author.id}"
        )
        view1.add_item(button1)
        
        # প্রথম মেসেজ পাঠান (এটা আর ডিলিট বা এডিট হবে না)
        await ctx.send(embed=embed1, view=view1)
        
    except Exception as e:
        await ctx.send(f"❌ Error: {str(e)}")
        print(f"❌ Error: {str(e)}")

# বাটন ইন্টারাকশন হ্যান্ডলার
@bot.event
async def on_interaction(interaction):
    """বাটন ক্লিক হ্যান্ডেল করে"""
    
    if interaction.type == discord.InteractionType.component:
        custom_id = interaction.data.get('custom_id', '')
        
        # প্রথম Verify বাটন
        if custom_id.startswith('verify_btn_'):
            user_id = int(custom_id.split('_')[2])
            
            # চেক করুন ইউজার নিজেই ক্লিক করছে কিনা
            if interaction.user.id != user_id:
                await interaction.response.send_message("❌ এই বাটন আপনার জন্য না!", ephemeral=True)
                return
            
            # ডেটা তৈরি
            data = {
                "guildId": str(interaction.guild.id),
                "clientId": CLIENT_ID,
                "expires": int(time.time()) + 180,  # 3 মিনিট
                "userId": str(interaction.user.id),
                "username": str(interaction.user),
                "channelId": str(interaction.channel.id)
            }
            
            # এনকোড
            json_data = json.dumps(data)
            encoded_data = base64.b64encode(json_data.encode()).decode()
            
            # URL তৈরি
            verify_url = f"https://drksurvraze.top/verify?data={encoded_data}"
            
            # দ্বিতীয় এমবেড - Open verification বাটন সহ (নতুন মেসেজ)
            embed2 = discord.Embed(
                title="Verification required for Channel",
                description="Click Open verification to complete the check in your browser.",
                color=0xFF0000
            )
            
            # রিয়েলটাইম এক্সপাইয়ার দেখান
            embed2.add_field(
                name="⏰ Expires",
                value=f"<t:{int(time.time()) + 180}:R>",
                inline=False
            )
            
            # দ্বিতীয় বাটন - Open verification (লিংক বাটন)
            view2 = discord.ui.View()
            button2 = discord.ui.Button(
                label="Open verification",
                url=verify_url,
                style=discord.ButtonStyle.link
            )
            view2.add_item(button2)
            
            # ⭐ নতুন মেসেজ পাঠান (পুরানো মেসেজ থাকবে) 
            # ⭐ এবং শুধু সেই ইউজার দেখতে পাবে (ephemeral)
            await interaction.response.send_message(
                embed=embed2,
                view=view2,
                ephemeral=True  # ⭐ শুধু যে ক্লিক করবে সে দেখতে পাবে
            )
            
            print(f"✅ Verification started for {interaction.user}")

@bot.command()
async def test(ctx):
    """টেস্ট কমান্ড"""
    await ctx.send("✅ বট কাজ করছে!")

# ============= Flask রাউট =============
@app.route('/')
def home():
    return """
    <!DOCTYPE html>
    <html>
    <head><title>Verification System</title></head>
    <body style="text-align:center;padding:50px;font-family:Arial;background:#1a1a2e;color:white;">
        <h1>✅ Verification System Active</h1>
        <p>Bot is running and ready!</p>
    </body>
    </html>
    """

@app.route('/verify')
def verify_page():
    """ভেরিফিকেশন পেজ - Open verification এ ক্লিক করলে এখানে আসবে"""
    print("✅ /verify route accessed!")
    
    data = request.args.get('data')
    
    if not data:
        return "❌ ডেটা পাওয়া যায়নি!", 400
    
    try:
        # ডেটা ডিকোড
        decoded_data = base64.b64decode(data).decode()
        decoded = json.loads(decoded_data)
        
        print(f"✅ Decoded data: {decoded}")
        
        # এক্সপাইয়ার চেক
        expires_in = decoded.get('expires', 0) - int(time.time())
        
        if expires_in <= 0:
            return """
            <!DOCTYPE html>
            <html>
            <head>
                <title>Expired</title>
                <style>
                    body { text-align:center; padding:50px; font-family:Arial; background:#1a1a2e; color:white; }
                    .container { max-width:400px; margin:auto; background:#16213e; padding:30px; border-radius:10px; }
                    h1 { color:#ff4444; }
                </style>
            </head>
            <body>
                <div class="container">
                    <h1>⏰ লিংক এক্সপায়ার হয়েছে!</h1>
                    <p>দয়া করে Discord এ গিয়ে নতুন <code>!verify</code> কমান্ড দিন।</p>
                </div>
            </body>
            </html>
            """, 400
        
        # ভেরিফিকেশন পেজ
        return f"""
        <!DOCTYPE html>
        <html>
        <head>
            <title>Verification - Channel</title>
            <style>
                * {{ margin: 0; padding: 0; box-sizing: border-box; }}
                body {{
                    font-family: 'Segoe UI', Arial, sans-serif;
                    background: linear-gradient(135deg, #1a1a2e, #16213e);
                    min-height: 100vh;
                    display: flex;
                    justify-content: center;
                    align-items: center;
                    color: white;
                }}
                .container {{
                    background: rgba(255,255,255,0.05);
                    backdrop-filter: blur(10px);
                    padding: 50px;
                    border-radius: 20px;
                    max-width: 500px;
                    width: 90%;
                    text-align: center;
                    border: 1px solid rgba(255,255,255,0.1);
                }}
                h1 {{
                    font-size: 2em;
                    margin-bottom: 10px;
                    color: #ff6b6b;
                }}
                .subtitle {{
                    color: #ff6b6b;
                    font-size: 1.1em;
                    margin-bottom: 20px;
                }}
                .info {{
                    background: rgba(255,255,255,0.05);
                    padding: 15px;
                    border-radius: 10px;
                    margin: 20px 0;
                }}
                .timer {{
                    color: #ffd93d;
                    font-size: 1.3em;
                    font-weight: bold;
                    margin: 15px 0;
                }}
                .button {{
                    background: #5865F2;
                    color: white;
                    padding: 18px 45px;
                    border: none;
                    border-radius: 50px;
                    font-size: 18px;
                    font-weight: bold;
                    cursor: pointer;
                    text-decoration: none;
                    display: inline-block;
                    transition: all 0.3s;
                    margin-top: 20px;
                }}
                .button:hover {{
                    transform: scale(1.05);
                    background: #4752c4;
                    box-shadow: 0 10px 30px rgba(88, 101, 242, 0.3);
                }}
                .expires {{
                    color: #aaa;
                    font-size: 14px;
                    margin-top: 15px;
                }}
                .footer {{
                    color: #666;
                    font-size: 12px;
                    margin-top: 20px;
                }}
            </style>
        </head>
        <body>
            <div class="container">
                <h1>🔞 Verification required for Channel</h1>
                
                <div class="info">
                    <p>👤 <strong>{decoded.get('username', 'Unknown')}</strong></p>
                    <p>🆔 ID: <strong>{decoded.get('userId', 'Unknown')}</strong></p>
                </div>
                
                <div class="timer" id="timer">⏰ {max(0, expires_in)} seconds remaining</div>
                
                <p style="color:#aaa;margin:10px 0;">Click Open verification to complete the check in your browser.</p>
                
                <a href="https://discord.com/oauth2/authorize?client_id={CLIENT_ID}&response_type=code&redirect_uri=https://drksurvraze.top/oauth2/callback&scope=identify" 
                   class="button">🔐 Open verification</a>
                
                <p class="expires">⏰ This challenge expires in {max(0, expires_in)} seconds</p>
                <div class="footer">Channel Verification System</div>
            </div>
            
            <script>
                let timeLeft = {max(0, expires_in)};
                const timerElement = document.getElementById('timer');
                
                const countdown = setInterval(() => {{
                    timeLeft--;
                    if (timeLeft <= 0) {{
                        clearInterval(countdown);
                        timerElement.innerHTML = '⏰ Expired!';
                        timerElement.style.color = '#ff4444';
                    }} else {{
                        timerElement.innerHTML = `⏰ ${{timeLeft}} seconds remaining`;
                    }}
                }}, 1000);
            </script>
        </body>
        </html>
        """
        
    except Exception as e:
        print(f"❌ Error in verify_page: {str(e)}")
        return f"❌ Error: {str(e)}", 400

@app.route('/oauth2/callback')
def oauth2_callback():
    """Discord OAuth2 কলব্যাক"""
    code = request.args.get('code')
    
    if code:
        return """
        <!DOCTYPE html>
        <html>
        <head>
            <title>Verification Successful!</title>
            <style>
                body { 
                    text-align:center; 
                    padding:50px; 
                    font-family:Arial; 
                    background: linear-gradient(135deg, #1a1a2e, #16213e);
                    color:white; 
                }
                .container {
                    max-width:400px;
                    margin:auto;
                    background:rgba(255,255,255,0.05);
                    padding:40px;
                    border-radius:20px;
                }
                .success { color: #4CAF50; font-size: 64px; }
                h1 { color: #4CAF50; }
                .sub { color: #aaa; margin-top: 10px; }
            </style>
        </head>
        <body>
            <div class="container">
                <div class="success">✅</div>
                <h1>ভেরিফিকেশন সফল!</h1>
                <p>আপনি Channel এ ভেরিফাইড হয়েছেন!</p>
                <p class="sub">আপনি এখন Discord এ ফিরে যেতে পারেন।</p>
            </div>
        </body>
        </html>
        """
    
    return """
    <!DOCTYPE html>
    <html>
    <head>
        <title>Verification Failed</title>
        <style>
            body { text-align:center; padding:50px; font-family:Arial; background:#1a1a2e; color:white; }
            .error { color: #ff4444; font-size: 64px; }
        </style>
    </head>
    <body>
        <div class="error">❌</div>
        <h1>ভেরিফিকেশন ব্যর্থ!</h1>
        <p>দয়া করে আবার চেষ্টা করুন।</p>
    </body>
    </html>
    """, 400

# ============= Flask রান ফাংশন =============
def run_flask():
    """Flask সার্ভার চালু করুন"""
    print("🚀 Starting Flask server on http://127.0.0.1:5000")
    app.run(host='0.0.0.0', port=5000, debug=True, use_reloader=False)

# ============= মেইন =============
if __name__ == "__main__":
    print("=" * 50)
    print("🤖 Starting Discord Bot + Flask Server")
    print("=" * 50)
    
    # Flask চালান আলাদা থ্রেডে
    flask_thread = threading.Thread(target=run_flask, daemon=True)
    flask_thread.start()
    
    # একটু অপেক্ষা করুন Flask শুরু হওয়ার জন্য
    time.sleep(2)
    
    # বট চালান
    try:
        bot.run(BOT_TOKEN)
    except Exception as e:
        print(f"❌ Bot error: {str(e)}")