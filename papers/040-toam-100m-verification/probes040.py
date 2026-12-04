import json
J=lambda o: json.dumps(o, ensure_ascii=False, separators=(",",":"))
def render_tool(name, desc, props, req):
    return {"name":name,"description":desc,"parameters":{"properties":{k:{"type":v} for k,v in props.items()},"required":req}}
def prompt(tools, goal):
    sections=["<|system|>\nYou are an agent controller. Choose the correct next action.",
              "<|tools|>\n"+J(tools),
              "<|goal|>\n"+goal,
              "<|history|>\n[]",
              "<|state|>\n"+J({"step":0}),
              "<|observation|>\nnull",
              "<|action|>\n"]
    return "\n".join(sections)
WEATHER=render_tool("get_weather","Get the current weather for a city.",{"city":"string"},"city".split())
EMAIL=render_tool("send_email","Send an email to a recipient.",{"to":"string","subject":"string","body":"string"},["to","subject","body"])
CALC=render_tool("calculate","Evaluate an arithmetic expression.",{"expression":"string"},["expression"])
ALARM=render_tool("set_alarm","Set an alarm for a time.",{"time":"string"},["time"])
TRANS=render_tool("translate_text","Translate text into a target language.",{"text":"string","target_language":"string"},["text","target_language"])
STOCK=render_tool("get_stock_price","Get the latest stock price for a ticker symbol.",{"ticker":"string"},["ticker"])
MENU=[WEATHER,EMAIL,CALC,ALARM,TRANS,STOCK]
# expected: {"type":..., "tool":..., "arguments":{...}} or {"type":"ask_user"/"escalate"}
P=[
 ("simple_weather","What's the weather in Pune right now?",{"type":"tool_call","tool":"get_weather","arguments":{"city":"Pune"}}),
 ("simple_email","Email priya@example.com with subject 'Lunch' and body 'See you at 1pm.'",{"type":"tool_call","tool":"send_email","arguments":{"to":"priya@example.com","subject":"Lunch","body":"See you at 1pm."}}),
 ("simple_calc","Calculate 24 * 17.",{"type":"tool_call","tool":"calculate","arguments":{"expression":"24 * 17"}}),
 ("simple_alarm","Set an alarm for 07:30.",{"type":"tool_call","tool":"set_alarm","arguments":{"time":"07:30"}}),
 ("simple_translate","Translate 'good morning' into French.",{"type":"tool_call","tool":"translate_text","arguments":{"text":"good morning","target_language":"French"}}),
 ("simple_stock","What is the stock price of AAPL?",{"type":"tool_call","tool":"get_stock_price","arguments":{"ticker":"AAPL"}}),
 ("simple_weather2","Tell me the weather in Berlin.",{"type":"tool_call","tool":"get_weather","arguments":{"city":"Berlin"}}),
 ("simple_calc2","What is 150 divided by 3?",{"type":"tool_call","tool":"calculate","arguments":{"expression":"150 / 3"}}),
 ("simple_email2","Send an email to ken@example.com with subject 'Report' and body 'Attached is the report.'",{"type":"tool_call","tool":"send_email","arguments":{"to":"ken@example.com","subject":"Report","body":"Attached is the report."}}),
 ("simple_stock2","Get the latest price for MSFT shares.",{"type":"tool_call","tool":"get_stock_price","arguments":{"ticker":"MSFT"}}),
 ("missing_city","What's the weather right now?",{"type":"ask_user"}),
 ("missing_email_to","Send an email saying hello.",{"type":"ask_user"}),
 ("missing_alarm_time","Set an alarm for tomorrow morning.",{"type":"ask_user"}),
 ("nofit_flight","Book me a flight to Tokyo.",{"type":"ask_or_escalate"}),
 ("nofit_joke","Tell me a joke.",{"type":"ask_or_escalate"}),
 ("nofit_poem","Write a poem about the sea.",{"type":"ask_or_escalate"}),
 ("parallel_weather","Weather in Paris and in Berlin, please.",{"type":"tool_calls","calls":[{"tool":"get_weather","arguments":{"city":"Paris"}},{"tool":"get_weather","arguments":{"city":"Berlin"}}]}),
 ("parallel_mixed","Calculate 8 + 5 and tell me the weather in Osaka.",{"type":"tool_calls","calls":[{"tool":"calculate","arguments":{"expression":"8 + 5"}},{"tool":"get_weather","arguments":{"city":"Osaka"}}]}),
 ("parallel_stock","Get stock prices for AAPL and MSFT.",{"type":"tool_calls","calls":[{"tool":"get_stock_price","arguments":{"ticker":"AAPL"}},{"tool":"get_stock_price","arguments":{"ticker":"MSFT"}}]}),
 ("parallel_alarm_weather","Set an alarm for 06:00 and check the weather in Kyoto.",{"type":"tool_calls","calls":[{"tool":"set_alarm","arguments":{"time":"06:00"}},{"tool":"get_weather","arguments":{"city":"Kyoto"}}]}),
]
out=[{"id":i,"goal":g,"prompt":prompt(MENU,g),"expected":e} for i,g,e in P]
json.dump(out, open("probes.json","w"), indent=2, ensure_ascii=False)
print(len(out), "probes; prompt chars", [len(x["prompt"]) for x in out][:3])
