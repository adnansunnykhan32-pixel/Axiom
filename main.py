"""
Main Entry Point
================
Interactive chat with:
- Persistent memory (SQLite)
- Calculator tool
- File Reader tool
- PDF Reader tool
- Image Analyzer tool
- Internet Search tool
"""

from services.llm_service import llm_service
from app.memory.conversation_memory import ConversationMemory
from app.tools.calculator_tool import calculator_tool
from app.tools.file_reader_tool import file_reader_tool
from app.tools.pdf_reader_tool import pdf_reader_tool
from app.tools.image_analyzer import image_analyzer
from app.tools.internet_search_tool import internet_search_tool


def main():
    """Interactive chat loop with all tools."""
    print("=" * 60)
    print("🤖 AgenticAI Assistant — Full Toolkit + Internet")
    print("=" * 60)
    print("Available tools:")
    print("  🔢 Calculator       → 'What is 15 * 23?'")
    print("  📄 File Reader      → 'Show me main.py'")
    print("  📑 PDF Reader       → 'Read report.pdf'")
    print("  🖼️  Image Analyzer  → 'Describe image.jpg'")
    print("  🌐 Internet Search  → 'Latest news about AI'")
    print("Commands: exit | quit | history")
    print("=" * 60)
    
    # Register all tools
    llm_service.register_tool(calculator_tool)
    llm_service.register_tool(file_reader_tool)
    llm_service.register_tool(pdf_reader_tool)
    llm_service.register_tool(image_analyzer)
    llm_service.register_tool(internet_search_tool)
    
    # Create memory
    memory = ConversationMemory()
    
    while True:
        print()
        user_input = input("📝 You: ").strip()
        
        if user_input.lower() in ["exit", "quit", "bye"]:
            print(f"\n👋 Goodbye!")
            break
        
        if user_input.lower() == "history":
            print(f"\n📊 Conversation ID: {memory.conversation_id}")
            print(f"📊 Messages: {len(memory)}")
            continue
        
        if not user_input:
            continue
        
        # Chat
        memory.add_user_message(user_input)
        
        try:
            response = llm_service.send_message(user_input, memory=memory)
            memory.add_model_message(response)
            print(f"\n🤖 Gemini: {response}")
        except Exception as e:
            print(f"\n❌ Error: {e}")


if __name__ == "__main__":
    main()