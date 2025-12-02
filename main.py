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
load_dotenv()

service=client.connect(
    host='localhost',
    port=8089,
    username='SPLUNK_USER_NAME',
    password='SPLUNK_PASSWORD'
)




tools=[]
for desc, query in spl_dict.items():
    """create function dynamically"""
    def make_tool(q):
        @tool(desc)
        def dynamic_tool():
            """Splunk query tool"""
            return q
        return dynamic_tool
    tools.append(make_tool(query))


        


react_prompt = PromptTemplate(
    template=REACT_PROMPT_TEMPLATE,
    input_variables=["tools","tool_names","input","agent_scratchpad"]
).partial(format_instructions="")



llm=ChatGoogleGenerativeAI(model='gemini-2.5-flash',temperature=0)
structured_llm=llm.with_structured_output(AgentResponse)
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

chain=agent_executor | structured_llm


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
    print(response["output"])


if __name__ == "__main__":
    main()
