"""Test API keys to verify they work"""
import os
import asyncio
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

async def test_openai_key():
    """Test OpenAI API key"""
    api_key = os.getenv("OPENAI_API_KEY", "").strip()
    if not api_key or api_key.startswith("your-"):
        print("❌ OpenAI API key not configured")
        return False
    
    try:
        import openai
        client = openai.AsyncOpenAI(api_key=api_key)
        response = await client.chat.completions.create(
            model="gpt-3.5-turbo",
            messages=[{"role": "user", "content": "Say 'test'"}],
            max_tokens=5
        )
        print("✅ OpenAI API key is valid")
        return True
    except Exception as e:
        print(f"❌ OpenAI API key error: {e}")
        return False

async def test_anthropic_key():
    """Test Anthropic API key"""
    api_key = os.getenv("ANTHROPIC_API_KEY", "").strip()
    if not api_key or api_key.startswith("your-"):
        print("❌ Anthropic API key not configured")
        return False
    
    try:
        import anthropic
        client = anthropic.AsyncAnthropic(api_key=api_key)
        response = await client.messages.create(
            model="claude-3-haiku-20240307",
            messages=[{"role": "user", "content": "Say 'test'"}],
            max_tokens=5
        )
        print("✅ Anthropic API key is valid")
        return True
    except Exception as e:
        print(f"❌ Anthropic API key error: {e}")
        return False

async def main():
    print("Testing API Keys...")
    print("==================")
    
    openai_valid = await test_openai_key()
    anthropic_valid = await test_anthropic_key()
    
    print("\nSummary:")
    print("========")
    if openai_valid or anthropic_valid:
        print("✅ At least one API key is valid")
        if openai_valid:
            print("   - Using OpenAI")
        if anthropic_valid:
            print("   - Using Anthropic")
    else:
        print("❌ No valid API keys found!")
        print("\nPlease add a valid API key to your .env file:")
        print("- Get OpenAI key from: https://platform.openai.com/api-keys")
        print("- Get Anthropic key from: https://console.anthropic.com/")

if __name__ == "__main__":
    asyncio.run(main())