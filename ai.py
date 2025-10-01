import json
import os
from dotenv import load_dotenv
from openai import OpenAI

# Load environment variables
load_dotenv()

# Load the product catalog
try:
    with open('products.json', 'r') as f:
        catalog = json.load(f)
except FileNotFoundError:
    print("❌ Error: products.json not found")
    exit(1)

# Initialize OpenAI client with API key from env
try:
    client = OpenAI(api_key=os.getenv('OPENAI_API_KEY'))
except Exception as e:
    print(f"❌ Error initializing OpenAI client: {str(e)}")
    exit(1)

def recommend_product(user_query):
    if not user_query.strip():
        return "⚠️ Please enter a valid query."

    query_lower = user_query.lower()

    # Step 1: Try exact product name match first
    exact_matches = [
        p for p in catalog
        if p.get("name","").lower() == query_lower
    ]

    if exact_matches:
        # Return only exact product matches
        result = "# 📱 Product Details\n\n"
        product = exact_matches[0]  # Get the exact match
        result += f"## {product.get('name','N/A')}\n"
        result += f"**Price:** ${product.get('price','N/A')}\n\n"
        
        features = product.get("features", [])
        if features:
            result += "**Features:**\n"
            for f in features:
                result += f"- {f}\n"
        
        use_cases = product.get("use_cases", [])
        if use_cases:
            result += "\n**Best For:**\n"
            for case in use_cases:
                result += f"- {case}\n"
        
        return result

    # Step 2: Try partial matches if no exact match
    matching_products = [
        p for p in catalog
        if (any(feature.lower() in query_lower for feature in p.get("features", [])) or
            query_lower in p.get("name","").lower() or
            any(use_case.lower() in query_lower for use_case in p.get("use_cases", [])))
    ]

    if matching_products:
        result = "# 📋 Similar Products\n\n"
        for product in matching_products[:3]:  # Limit to 3 matches
            result += f"## {product.get('name','N/A')}\n"
            result += f"**Price:** ${product.get('price','N/A')}\n"
            features = product.get("features", [])
            if features:
                result += "**Features:**\n"
                for f in features:
                    result += f"- {f}\n"
            result += "\n---\n\n"
        return result

    # Step 3: Use GPT for recommendations if no matches found
    try:
        if not os.getenv('OPENAI_API_KEY'):
            return "❌ Error: OpenAI API key not found in environment variables"

        prompt = f"""
You are a product recommendation assistant.

User query: "{user_query}"

Catalog: {json.dumps(catalog, indent=2)}

Suggest 1–2 products from the catalog that best fit the user's needs.
Include:
- Product name
- Price
- Key features
- 1–2 sentences explaining why it is recommended
Format your response in Markdown.
"""
        response = client.chat.completions.create(
            model="gpt-4",
            messages=[{"role": "user", "content": prompt}],
            temperature=0.7,
            max_tokens=500
        )
        return response.choices[0].message.content
    except Exception as e:
        return f"❌ Error generating recommendation: {str(e)}"

def chatbot():
    print("\n🤖 Welcome to Product Recommender Chatbot!")
    print("Type 'help' for example queries, or 'exit' to quit")
    print("-" * 50)

    while True:
        try:
            query = input("\nYou: ").strip()

            if not query:
                print("⚠️ Please enter a valid query.")
                continue

            if query.lower() == "exit":
                print("\n👋 Thank you for using Product Recommender. Goodbye!")
                break

            if query.lower() == "help":
                print("""
# 💡 Example Queries:
- "Show me gaming laptops"
- "I need a business laptop"
- "Looking for something with good RAM"
- "What's good for programming?"
- "Recommend a laptop under $1300"
                """)
                continue

            result = recommend_product(query)
            print(f"\n{result}")

        except KeyboardInterrupt:
            print("\n👋 Goodbye!")
            break
        except Exception as e:
            print(f"❌ Error: {str(e)}")

if __name__ == "__main__":
    chatbot()