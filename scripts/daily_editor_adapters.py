"""Provider adapters for the daily editor. Live execution is deliberately disabled
until shared admission and account quota verification are implemented.
"""
import json
from daily_content import editor_prompt,model_for,assemble

def build_request(source,kind):
    prompt=editor_prompt(source)
    model=model_for(kind)
    if kind=="general":
        return {"provider":"gemini","model":model,"path":"/v1beta/models/"+model+":generateContent",
                "body":{"contents":[{"parts":[{"text":prompt}]}],"generationConfig":{"temperature":0,"maxOutputTokens":900,"responseMimeType":"application/json"}}}
    return {"provider":"groq","model":model,"body":{"model":model,"messages":[{"role":"user","content":prompt}],"temperature":0,"max_completion_tokens":1450,"reasoning_effort":"low","response_format":{"type":"json_object"}}}

def decode(source,kind,response):
    if kind=="general":
        rows=response["candidates"]
        if len(rows)!=1 or rows[0].get("finishReason")!="STOP":raise ValueError("incomplete Gemini response")
        answer="".join(p.get("text","") for p in rows[0]["content"]["parts"] if not p.get("thought"))
        usage=response["usageMetadata"]
        counts=(usage["promptTokenCount"],usage["candidatesTokenCount"])
    else:
        rows=response["choices"]
        if len(rows)!=1 or rows[0].get("finish_reason")!="stop":raise ValueError("incomplete Groq response")
        answer=rows[0]["message"]["content"];usage=response["usage"]
        counts=(usage["prompt_tokens"],usage["completion_tokens"])
    if any(type(x)!=int or x<0 for x in counts):raise ValueError("invalid usage")
    editor=json.loads(answer)
    assemble(source,editor)
    return editor,{"model":model_for(kind),"input":counts[0],"output":counts[1]}

def live_call(*args,**kwargs):
    raise RuntimeError("BLOCKED: shared cross-runner quota admission not implemented")
