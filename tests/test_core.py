from http_rest.core import TicketAPI, make_token, tls_handshake_concept, verify_token


def test_get_events_200(): assert TicketAPI().handle("GET","/events").status==200
def test_get_seats(): assert TicketAPI().handle("GET","/events/evt-1/seats").body["B12"]=="available"
def test_unknown_event_404(): assert TicketAPI().handle("GET","/events/zzz/seats").status==404
def test_unknown_route_404(): assert TicketAPI().handle("GET","/admin").status==404
def test_method_not_allowed_405(): assert TicketAPI().handle("DELETE","/events").status==405
def test_create_event_201():
    r=TicketAPI().handle("POST","/events",token=make_token("op"),payload={"id":"evt-2","name":"Harbor Nights"})
    assert r.status==201
def test_create_duplicate_409():
    assert TicketAPI().handle("POST","/events",token=make_token("op"),payload={"id":"evt-1"}).status==409
def test_no_token_401(): assert TicketAPI().handle("POST","/events/evt-1/seats/B12").status==401
def test_tampered_token_401():
    tok=make_token("fan-1")
    assert TicketAPI().handle("POST","/events/evt-1/seats/B12",token=tok[:-2]+"zz").status==401
def test_expired_token_rejected():
    assert verify_token(make_token("fan-1",exp=1000),now=2000) is None
def test_stateless_verify_fresh_instance():
    tok=make_token("fan-1")
    assert TicketAPI().handle("POST","/events/evt-1/seats/B12",token=tok).status==200
def test_double_book_409():
    api=TicketAPI(); tok=make_token("fan-1")
    api.handle("POST","/events/evt-1/seats/B12",token=tok)
    assert api.handle("POST","/events/evt-1/seats/B12",token=tok).status==409
def test_plaintext_rejected():
    assert TicketAPI().handle("GET","/events",scheme="http").status==403
def test_tls_no_common_version():
    assert tls_handshake_concept(("TLS1.0",),("TLS1.3",))["ok"] is False
def test_tls_steps_order():
    steps=tls_handshake_concept()["steps"]
    assert steps[0].startswith("ClientHello") and "encrypted" in steps[-1]
