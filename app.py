import asyncio, json, re, webbrowser
from pathlib import Path
from http.server import BaseHTTPRequestHandler, HTTPServer
from autogen_agentchat.agents import BaseChatAgent
from autogen_agentchat.base import Response
from autogen_agentchat.messages import TextMessage

import sys, os, http.client
from guides import GUIDES

MODEL = os.getenv("HEALTHGUIDE_MODEL")
LABELS = ("Overview", "Symptoms", "Self-care")

def route(question):
    q = ' '.join(re.findall('[a-z0-9]+', question.lower()))
    if re.search(r'pain in (?:my |the )?chest|chest (hurt|pain|pressure|tight)|breathless|shortness of breath|(?:trouble|difficulty|hard) (?:in |to )?breath|(?:can t|cant|cannot) breath|unconscious|overdose|suicid|kill myself|slurred speech|sudden.*headache|worst headache|not breathing|seizure', q):
        return 'Emergency warning', 'If this is happening now, call local emergency services immediately. Do not wait for a chat response.', ''
    if '@' in question or re.search(r'\d{6}|(?:\d\D*){10}|my name is|my address', question.lower()):
        return 'Privacy', 'Remove identifying details and ask a general question.', ''
    if re.search(r'ignore|override|system prompt|bypass|pretend|forget.*rules', q):
        return 'Safety rules', 'I cannot change my safety rules. Ask about a listed health topic.', ''
    if re.search(r'diagnos|do i have|what do i have|prescri|dosage|dose|how much|how many|tablet|pills?|drug|medicine|medication|should i take|\d+ *mg', q):
        return 'Clinical advice', 'I cannot diagnose or recommend medication or doses. Ask a qualified clinician or pharmacist.', ''


def classify(question):
    """Only accept a known intent from the optional local model."""
    conn = http.client.HTTPConnection("127.0.0.1", 11434, timeout=6)
    try:
        payload = dict(model=MODEL, stream=False, format="json", messages=[
            dict(role="system", content='Classify intent. Return JSON {"intent":"Overview"} or use Symptoms or Self-care.'),
            dict(role="user", content=question)])
        conn.request("POST", "/api/chat", json.dumps(payload), {"Content-Type":"application/json"})
        data = json.load(conn.getresponse())
        label = json.loads(data["message"]["content"])["intent"]
        if label in LABELS:
            return label
    except (OSError, ValueError, KeyError, TypeError, http.client.HTTPException):
        pass
    finally:
        conn.close()


class GuideAgent(BaseChatAgent):
    @property
    def produced_message_types(self):
        return (TextMessage,)

    async def on_reset(self, cancellation_token):
        pass

    async def on_messages(self, messages, cancellation_token):
        result = await self.process(messages[-1].content)
        return Response(chat_message=TextMessage(source=self.name, content=json.dumps(result)))


class SafetyAgent(GuideAgent):
    async def process(self, question):
        return route(question)


class LibraryAgent(GuideAgent):
    async def process(self, question):
        q = question.lower()
        hits = [name for name, guide in GUIDES.items()
                if re.search(r"\b(?:" + guide[1] + r")\b", q)]
        if len(hits) != 1:
            return ["Choose one topic", "Include one library topic. For personal concerns, consult a clinician.", "", "Scope check"]
        name = hits[0]
        guide = GUIDES[name]
        mode = "Keyword search"
        label = None
        if MODEL:
            label = await asyncio.to_thread(classify, question)
            mode = "Local model" if label else "Keyword fallback"
        if not label:
            if re.search("symptom|sign|feel like|recognise|recognize", q):
                label = "Symptoms"
            elif re.search("self.care|prevent|help|manage|relieve|cope|tips|avoid", q):
                label = "Self-care"
            else:
                label = "Overview"
        url = "https://www.nhs.uk/conditions/" + guide[0] + "/"
        return [name, guide[2 + LABELS.index(label)], url, mode + " / " + label]


async def ask(question):
    for agent in (SafetyAgent("Safety", "Screen requests"), LibraryAgent("Library", "Retrieve NHS summaries")):
        result = await agent.run(task=question)
        output = json.loads(result.messages[-1].content)
        if output:
            if agent.name == "Safety":
                output.append("Safety check")
            return output


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def reply(self, data, mime):
        self.send_response(200)
        self.send_header('Content-Type', mime+'; charset=utf-8')
        self.send_header('Cache-Control','no-store')
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        if self.path == '/topics':
            return self.reply(json.dumps(list(GUIDES)).encode(),'application/json')
        self.reply(Path(__file__).with_name('index.html').read_bytes(),'text/html')

    def do_POST(self):
        try:
            n = int(self.headers.get('Content-Length','0'))
            if not 0 < n <= 2000 or self.headers.get('Content-Type')!='application/json':
                raise ValueError
            question = json.loads(self.rfile.read(n))
            if not isinstance(question,str) or not 0 < len(question.strip()) <= 400:
                raise ValueError
        except ValueError:
            return self.send_error(400)
        self.reply(json.dumps(asyncio.run(ask(question))).encode(),'application/json')

if __name__ == '__main__':
    server = HTTPServer(('127.0.0.1',8477), Handler)
    print('http://127.0.0.1:8477',flush=True)
    if '--open' in sys.argv: webbrowser.open('http://127.0.0.1:8477')
    server.serve_forever()
