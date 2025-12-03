from dotenv import load_dotenv
from spl_dict import spl_dict
from langchain.tools import tool
import splunklib.client as client
import splunklib.results as results
from langchain_classic.agents import create_react_agent, AgentExecutor
from langchain_core.prompts import PromptTemplate
from langchain_google_genai import ChatGoogleGenerativeAI
from prompts import REACT_PROMPT_TEMPLATE
from schemas import AgentResponse
import os
from langchain_core.runnables import RunnableLambda

load_dotenv()

service=client.connect(
    host='localhost',
    port=8089,
    username=os.getenv("SPLUNK_USER"),
    password=os.getenv("SPLUNK_PASSWORD")
)


def execute_splunk_query(query: str) -> str:
    """Execute a Splunk query and return results as a string."""
    try:
        # Create search job
        job = service.jobs.create(query, earliest_time="-24h", latest_time="now")
        
        # Wait for job to complete
        import time
        while not job.is_done():
            time.sleep(0.5)
        
        # Get results
        result_stream = job.results(output_mode='json', count=100)
        reader = results.JSONResultsReader(result_stream)
        
        results_list = []
        for result in reader:
            if isinstance(result, dict):
                results_list.append(result)
        
        # Format output
        if len(results_list) == 0:
            return f"Query executed successfully. No results found.\nQuery: {query}"
        
        output = f"Query executed successfully. Found {len(results_list)} results.\n"
        output += f"Query: {query}\n\n"
        output += "Sample results (first 5):\n"
        
        for i, result in enumerate(results_list[:5], 1):
            output += f"\nResult {i}:\n"
            # Show only relevant fields, exclude internal Splunk metadata
            for key, value in result.items():
                if not key.startswith('_') or key in ['_time', '_raw']:
                    output += f"  {key}: {value}\n"
        
        return output
    except Exception as e:
        return f"Error executing query: {str(e)}\nQuery attempted: {query}"


tools=[]
for desc, query in spl_dict.items():
    """create function dynamically"""
    def make_tool(description,spl_query):
        @tool(description)
        def dynamic_tool():
            """Splunk query tool"""
            return execute_splunk_query(spl_query)
        return dynamic_tool
    tools.append(make_tool(desc,query))


        


react_prompt = PromptTemplate(
    template=REACT_PROMPT_TEMPLATE,
    input_variables=["tools","tool_names","input","agent_scratchpad"]
).partial(format_instructions="")



llm=ChatGoogleGenerativeAI(model='gemini-2.5-flash',temperature=0)
agent=create_react_agent(
    llm=llm,
    tools=tools,
    prompt=react_prompt
)

agent_executor=AgentExecutor(
    agent=agent,
    tools=tools,
    verbose=True,
    handle_parsing_errors=True
)



def parse_to_structured(agent_result: dict) -> AgentResponse:
    """Parse agent output to structured response."""
    output_text = agent_result.get("output", "")
    
    # Extract information from the text output
    return AgentResponse(
        query="See agent reasoning",
        summary=output_text[:200] + "..." if len(output_text) > 200 else output_text,
        results=None,
        reasoning=output_text
    )

chain=agent_executor | RunnableLambda(parse_to_structured) 


desc_tools = "\n".join([f"{t.name}: {t.description}" for t in tools])
names_of_tools = ", ".join([t.name for t in tools])


def main():
    print("Hello from splunk-agents1!")
    x=input("enter your task:")
    response=chain.invoke(
        
    {
        "tools": desc_tools,
        "tool_names": names_of_tools,
        "format_instructions": "Provide structured report: summary, suspicious IPs/hosts, likely attack pattern, recommended actions",
        "input": x,
        "agent_scratchpad": ""
    }


    )
    print("\n=== STRUCTURED RESPONSE ===")
    print(f"Summary: {response.summary}")
    print(f"\nFull Reasoning:\n{response.reasoning}")


if __name__ == "__main__":
    main()
