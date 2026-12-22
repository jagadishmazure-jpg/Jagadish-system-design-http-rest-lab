import pathlib
import sys

sys.path.insert(0,str(pathlib.Path(__file__).parent/"src"))
from http_rest.core import TicketAPI, make_token

api=TicketAPI()
assert api.handle("POST","/events/evt-1/seats/B12").status==401; print("PASS unauthenticated booking rejected 401")
tok=make_token("fan-1"); bad=tok.split(".")[0]+".deadbeef"
assert api.handle("POST","/events/evt-1/seats/B12",token=bad).status==401; print("PASS forged token rejected 401")
assert api.handle("GET","/events",scheme="http").status==403; print("PASS plaintext bypass rejected when TLS required")
api.handle("POST","/events/evt-1/seats/B12",token=tok)
assert api.handle("POST","/events/evt-1/seats/B12",token=make_token("fan-2")).status==409; print("PASS seat double-sell rejected 409")
print("EVAL GATE: PASS")
