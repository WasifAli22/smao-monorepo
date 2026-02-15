"""
Detailed Twitter API Authentication Diagnostic
"""
import os
import sys
from urllib.parse import unquote
from dotenv import load_dotenv
import tweepy

load_dotenv()

api_key = os.getenv('TWITTER_API_KEY', '').strip()
api_secret = os.getenv('TWITTER_API_SECRET', '').strip()
access_token = os.getenv('TWITTER_ACCESS_TOKEN', '').strip()
access_secret = os.getenv('TWITTER_ACCESS_SECRET', '').strip()
bearer_token = os.getenv('TWITTER_BEARER_TOKEN', '').strip()

# URL-decode bearer token if needed
bearer_decoded = unquote(bearer_token)

print("=" * 60)
print("  TWITTER API DIAGNOSTIC")
print("=" * 60)
print(f"\nAPI Key length:       {len(api_key)} chars")
print(f"API Secret length:    {len(api_secret)} chars")
print(f"Access Token length:  {len(access_token)} chars")
print(f"Access Secret length: {len(access_secret)} chars")
print(f"Bearer Token length:  {len(bearer_token)} chars")

if '%' in bearer_token:
    print(f"\n⚠️  Bearer token contains URL-encoded chars!")
    print(f"   Raw:     {bearer_token[:40]}...")
    print(f"   Decoded: {bearer_decoded[:40]}...")

print("\n" + "=" * 60)
print("  TEST 1: OAuth 1.0a ONLY (no bearer token)")
print("=" * 60)

try:
    client1 = tweepy.Client(
        consumer_key=api_key,
        consumer_secret=api_secret,
        access_token=access_token,
        access_token_secret=access_secret,
    )
    me = client1.get_me()
    print(f"✅ OAuth 1.0a works! User: @{me.data.username}")
    
    # Try posting
    print("\n   Posting test tweet...")
    response = client1.create_tweet(text="Hello from SMAO bot! 🤖 #SMAO #test")
    tweet_id = response.data['id']
    print(f"   ✅ Tweet posted! ID: {tweet_id}")
    print(f"   URL: https://twitter.com/i/status/{tweet_id}")
    
    # Delete the test tweet
    client1.delete_tweet(tweet_id)
    print(f"   🗑️  Test tweet deleted")
    sys.exit(0)
    
except tweepy.errors.Unauthorized as e:
    print(f"❌ OAuth 1.0a FAILED: 401 Unauthorized")
    print(f"   Response: {e.response.text if hasattr(e, 'response') else str(e)}")
    
except Exception as e:
    print(f"❌ OAuth 1.0a error: {type(e).__name__}: {e}")

print("\n" + "=" * 60)
print("  TEST 2: Bearer Token ONLY (read-only)")
print("=" * 60)

try:
    client2 = tweepy.Client(bearer_token=bearer_decoded)
    me2 = client2.get_me()
    print(f"✅ Bearer Token works! Can read data.")
    
except tweepy.errors.Unauthorized as e:
    print(f"❌ Bearer Token FAILED: 401")
    print(f"   This means the Bearer Token itself is invalid")
    
except Exception as e:
    print(f"❌ Bearer error: {type(e).__name__}: {e}")

print("\n" + "=" * 60)
print("  TEST 3: OAuth 1.0a via V1.1 API")
print("=" * 60)

try:
    auth = tweepy.OAuth1UserHandler(api_key, api_secret, access_token, access_secret)
    api = tweepy.API(auth)
    user = api.verify_credentials()
    print(f"✅ V1.1 OAuth works! User: @{user.screen_name}")
    
except tweepy.errors.Unauthorized as e:
    print(f"❌ V1.1 OAuth FAILED: 401")
    print(f"   API response: {e.response.text if hasattr(e, 'response') else str(e)}")
    print(f"\n🔧 DIAGNOSIS: Your Consumer Key + Access Token combo is invalid.")
    print(f"   Make sure both come from the SAME app in developer.twitter.com")
    
except Exception as e:
    print(f"❌ V1.1 error: {type(e).__name__}: {e}")

print("\n" + "=" * 60)
print("  DONE")
print("=" * 60)
