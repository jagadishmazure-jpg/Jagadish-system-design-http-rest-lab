from .core import TicketAPI, make_token, tls_handshake_concept


def main():
    api=TicketAPI(); tok=make_token("fan-1")
    print("GET /events",api.handle("GET","/events").status)
    print("GET seats",api.handle("GET","/events/evt-1/seats").body)
    print("POST book B12 no token",api.handle("POST","/events/evt-1/seats/B12").status)
    print("POST book B12",api.handle("POST","/events/evt-1/seats/B12",token=tok).body)
    print("POST book B12 again",api.handle("POST","/events/evt-1/seats/B12",token=tok).status)
    print("DELETE /events",api.handle("DELETE","/events").status)
    print("plaintext http",api.handle("GET","/events",scheme="http").status)
    hs=tls_handshake_concept(); print("TLS concept:",hs["ok"],hs["version"])
    for s in hs["steps"]: print(" ",s)
if __name__=="__main__": main()
