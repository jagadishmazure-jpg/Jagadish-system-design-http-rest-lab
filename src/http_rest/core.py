"""HTTP/REST routing, stateless token check, TLS concept simulation.
Honest limit: token signature uses stdlib HMAC only to show the shape of
stateless verification; the TLS part is a step simulation, not real TLS."""
import base64
import hashlib
import hmac
import json
import time
from dataclasses import dataclass, field

SECRET = b"demo-only-secret-not-for-production"
def make_token(user, exp=None):
    payload={"sub":user,"exp":exp if exp is not None else int(time.time())+3600}
    body=base64.urlsafe_b64encode(json.dumps(payload).encode()).decode().rstrip("=")
    sig=hmac.new(SECRET,body.encode(),hashlib.sha256).hexdigest()[:32]
    return f"{body}.{sig}"
def verify_token(token, now=None):
    if not token or "." not in token: return None
    body,sig=token.rsplit(".",1)
    expect=hmac.new(SECRET,body.encode(),hashlib.sha256).hexdigest()[:32]
    if not hmac.compare_digest(sig,expect): return None
    try: payload=json.loads(base64.urlsafe_b64decode(body+"="*(-len(body)%4)))
    except (ValueError, KeyError): return None
    if payload.get("exp",0) < (now if now is not None else time.time()): return None
    return payload["sub"]
@dataclass
class Response:
    status: int; body: object
@dataclass
class TicketAPI:
    tls_required: bool = True
    events: dict = field(default_factory=lambda: {"evt-1":{"id":"evt-1","name":"River Lights","seats":{"B12":"available","B13":"available"}}})
    def handle(self, method, path, token=None, payload=None, scheme="https"):
        if self.tls_required and scheme!="https":
            return Response(403,{"error":"plaintext rejected: TLS required"})
        parts=[p for p in path.split("/") if p]
        if parts==["events"]:
            if method=="GET": return Response(200,list(self.events.values()))
            if method=="POST":
                if not verify_token(token): return Response(401,{"error":"unauthorized"})
                eid=(payload or {}).get("id")
                if not eid: return Response(400,{"error":"id required"})
                if eid in self.events: return Response(409,{"error":"event exists"})
                self.events[eid]={"id":eid,"name":payload.get("name",""),"seats":{}}
                return Response(201,self.events[eid])
            return Response(405,{"error":"method not allowed"})
        if len(parts)==3 and parts[0]=="events" and parts[2]=="seats":
            ev=self.events.get(parts[1])
            if not ev: return Response(404,{"error":"event not found"})
            if method=="GET": return Response(200,ev["seats"])
            return Response(405,{"error":"method not allowed"})
        if len(parts)==4 and parts[0]=="events" and parts[2]=="seats":
            ev=self.events.get(parts[1])
            if not ev or parts[3] not in ev["seats"]: return Response(404,{"error":"seat not found"})
            if method=="POST":
                if not verify_token(token): return Response(401,{"error":"unauthorized"})
                if ev["seats"][parts[3]]!="available": return Response(409,{"error":"seat already sold"})
                ev["seats"][parts[3]]="sold"
                return Response(200,{"seat":parts[3],"status":"sold"})
            return Response(405,{"error":"method not allowed"})
        return Response(404,{"error":"route not found"})
def tls_handshake_concept(client_versions=("TLS1.3",), server_versions=("TLS1.3","TLS1.2")):
    common=[v for v in client_versions if v in server_versions]
    if not common:
        return {"ok":False,"steps":["ClientHello","no common version -> handshake failure"]}
    return {"ok":True,"version":common[0],"steps":[
        "ClientHello (versions, cipher suites)","ServerHello (chosen version/suite)",
        "Certificate (server identity, verified by client)",
        "Key exchange (shared secret derived, never sent in plaintext)",
        "Finished (both sides confirm) -> encrypted application data"]}
