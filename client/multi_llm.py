from langchain_openai import ChatOpenAI
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_ollama import ChatOllama
from langchain_core.messages import ToolMessage
from server.pdf_tool import read_book_pages

class MultiModelClient:
    def __init__(self):
        # Initialize the 3 Brains
        # Note: Ensure API keys are in your environment variables
        self.models = {
            "OpenAI (GPT-4o)": ChatOpenAI(model="gpt-4o", temperature=0),
            "Google (Gemini)": ChatGoogleGenerativeAI(model="gemini-1.5-flash", temperature=0),
            "Meta (Llama 3.1)": ChatOllama(model="llama3.1", temperature=0)
        }

    def _run_agent_loop(self, model_name, model_instance, file_path):
        """
        The 'Protocol' logic: Ask Model -> Catch Tool Call -> Run Tool -> Reply
        """
        print(f"   [{model_name}] Starting analysis...")
        
        # 1. BIND TOOL (Plug the PDF tool into the model)
        model_with_tools = model_instance.bind_tools([read_book_pages])
        
        # 2. INITIAL PROMPT
        messages = [
            ("system", "You are a literary critic. Use the 'read_book_pages' tool to read the file. Summarize the key themes in 3 sentences."),
            ("human", f"Analyze this book file: {file_path}")
        ]
        
        # 3. FIRST PASS (Thinking)
        ai_msg = model_with_tools.invoke(messages)
        messages.append(ai_msg)
        
        # 4. TOOL EXECUTION LOOP    
        if ai_msg.tool_calls:
            for tool_call in ai_msg.tool_calls:
                print(f"      -> [{model_name}] Requested Tool: {tool_call['name']}")
                
                # Execute the Server Tool
                tool_output = read_book_pages.invoke(tool_call["args"])
                
                # Feed result back to Model
                messages.append(ToolMessage(content=tool_output, tool_call_id=tool_call["id"]))
            
            # 5. FINAL ANSWER (Synthesis)
            final_response = model_with_tools.invoke(messages)
            return final_response.content
            
        return ai_msg.content

    def summarize_everywhere(self, pdf_path: str):
        """Run the task across all models simultaneously."""
        results = {}
        for name, model in self.models.items():
            try:
                results[name] = self._run_agent_loop(name, model, pdf_path)
            except Exception as e:
                results[name] = f"Failed: {str(e)}"
        return results