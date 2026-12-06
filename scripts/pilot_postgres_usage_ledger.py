"""Isolated shared-ledger pilot: no provider transport or production configuration."""
import argparse
import json
import os
import secrets
import sys
import time

import psycopg

DDL = [
    """CREATE TABLE IF NOT EXISTS pilot_policy (
        scope text PRIMARY KEY, rpm int NOT NULL CHECK (rpm >= 2),
        rpd int NOT NULL CHECK (rpd >= 2), tpm int NOT NULL CHECK (tpm >= 2),
        tpd int CHECK (tpd >= 2), count_output boolean NOT NULL,
        day_kind text NOT NULL CHECK (day_kind IN ('rolling','pacific')),
        blocked_until timestamptz, paused boolean NOT NULL DEFAULT false)""",
    """CREATE TABLE IF NOT EXISTS pilot_calls (
        task text PRIMARY KEY, scope text NOT NULL REFERENCES pilot_policy(scope),
        owner text NOT NULL, reserved_at timestamptz NOT NULL, tokens int NOT NULL CHECK (tokens >= 0),
        state text NOT NULL CHECK (state IN ('pending','ok','quality_fail','unknown','http_429','http_503','overrun')))""",
    "CREATE INDEX IF NOT EXISTS pilot_calls_scope_time ON pilot_calls(scope,reserved_at)",
]

def connect():
    return psycopg.connect(os.environ["AI_LAB_PILOT_DSN"],autocommit=True,connect_timeout=4,
                           options="-c lock_timeout=4000 -c statement_timeout=8000")

def setup(c):
    with c.transaction():
        for statement in DDL:
            c.execute(statement)
        for scope in ("duplicate","rpm","rpd","tpm","tpd","unknown","fault","overrun"):
            params={
                "rpm":(5,500,5000,None,True,"rolling"),
                "rpd":(500,5,5000,None,True,"rolling"),
                "tpm":(500,500,10,None,False,"pacific"),
                "tpd":(500,500,5000,10,True,"rolling"),
            }.get(scope,(500,500,5000,None,True,"rolling"))
            c.execute("INSERT INTO pilot_policy(scope,rpm,rpd,tpm,tpd,count_output,day_kind) VALUES(%s,%s,%s,%s,%s,%s,%s) ON CONFLICT DO NOTHING",(scope,*params))

def tx(c):
    c.execute("SET TRANSACTION ISOLATION LEVEL READ COMMITTED")

def reserve(c,scope,task,inp,out):
    if not task or not 1<=inp<=1_000_000 or not 0<=out<=1_000_000:
        raise ValueError("invalid reservation")
    with c.transaction():
        tx(c)
        row=c.execute("""SELECT rpm,rpd,tpm,tpd,count_output,day_kind,blocked_until,paused
              FROM pilot_policy WHERE scope=%s FOR UPDATE""",(scope,)).fetchone()
        if row is None:
            return {"status":"unknown_scope"}
        rpm,rpd,tpm,tpd,count_output,day_kind,blocked_until,paused=row
        now, minute, day=c.execute("""WITH t AS (SELECT clock_timestamp() AS n)
              SELECT n,n-interval '1 minute',
                CASE WHEN %s='pacific' THEN
                  date_trunc('day',n AT TIME ZONE 'America/Los_Angeles') AT TIME ZONE 'America/Los_Angeles'
                ELSE n-interval '24 hours' END
              FROM t""",(day_kind,)).fetchone()
        if c.execute("SELECT 1 FROM pilot_calls WHERE task=%s",(task,)).fetchone():
            return {"status":"duplicate"}
        if paused or (blocked_until is not None and blocked_until>now):
            return {"status":"blocked"}
        tokens=inp+(out if count_output else 0)
        for window,nlimit,tlimit,label in ((minute,rpm,tpm,"minute"),(day,rpd,tpd,"day")):
            calls,used=c.execute("""SELECT count(*),coalesce(sum(tokens),0)
                 FROM pilot_calls WHERE scope=%s AND reserved_at >= %s""",(scope,window)).fetchone()
            if calls+1>nlimit*4//5 or (tlimit is not None and used+tokens>tlimit*4//5):
                return {"status":"limit_"+label}
        owner=secrets.token_urlsafe(18)
        inserted=c.execute("""INSERT INTO pilot_calls(task,scope,owner,reserved_at,tokens,state)
              VALUES (%s,%s,%s,%s,%s,'pending') ON CONFLICT(task) DO NOTHING RETURNING task""",
              (task,scope,owner,now,tokens)).fetchone()
        if not inserted:
            return {"status":"duplicate"}
    # Network admission could only happen after this committed transaction.
    return {"status":"reserved","owner":owner}

def finalize(c,scope,task,owner,state,inp=None,out=None,cooldown=60):
    if state not in {"ok","quality_fail","unknown","http_429","http_503"}:
        raise ValueError("invalid final state")
    with c.transaction():
        tx(c)
        policy=c.execute("SELECT count_output FROM pilot_policy WHERE scope=%s FOR UPDATE",(scope,)).fetchone()
        row=c.execute("""SELECT tokens FROM pilot_calls
              WHERE task=%s AND scope=%s AND owner=%s AND state='pending'""",(task,scope,owner)).fetchone()
        if not policy or not row:
            return False
        reserved=row[0]
        tokens=reserved
        if state in {"ok","quality_fail"}:
            if type(inp) is not int or type(out) is not int or min(inp,out)<0 or max(inp,out)>1_000_000:
                raise ValueError("confirmed token counts required")
            tokens=inp+(out if policy[0] else 0)
            if tokens>reserved:
                state="overrun"
                c.execute("UPDATE pilot_policy SET paused=true WHERE scope=%s",(scope,))
        elif state in {"http_429","http_503"}:
            seconds=max(60,min(int(cooldown),86400))
            c.execute("""UPDATE pilot_policy SET blocked_until=greatest(blocked_until,
                 clock_timestamp()+make_interval(secs => %s)) WHERE scope=%s""",(seconds,scope))
        c.execute("UPDATE pilot_calls SET tokens=%s,state=%s WHERE task=%s",(tokens,state,task))
    return True

def worker(c,name):
    gate=time.monotonic()+20
    # Workers synchronize using an independent table, not a shared filesystem.
    c.execute("INSERT INTO pilot_workers VALUES(%s)",(name,))
    while c.execute("SELECT count(*) FROM pilot_workers").fetchone()[0]<2:
        if time.monotonic()>=gate:
            raise RuntimeError("worker rendezvous timed out")
        time.sleep(.03)
    d=reserve(c,"duplicate","global-task",7,3)
    requests=[reserve(c,"rpm",name+"-r-"+str(i),1,0)["status"] for i in range(5)]
    print(json.dumps(dict(worker=name,duplicate=d["status"],admitted=requests.count("reserved"))))

def verify(c):
    st=lambda *a:reserve(c,*a)["status"]
    assert c.execute("SELECT count(*) FROM pilot_calls WHERE task='global-task'").fetchone()==(1,)
    assert c.execute("SELECT count(*) FROM pilot_calls WHERE scope='rpm'").fetchone()==(4,)
    assert st("rpd","global-task",1,0)=="duplicate"
    assert st("rpm","rpm-replay",1,0)=="limit_minute"
    for i in range(4): assert st("rpd","daily-"+str(i),1,0)=="reserved"
    c.execute("UPDATE pilot_calls SET reserved_at=clock_timestamp()-interval '2 minutes' WHERE scope='rpd'")
    assert st("rpd","daily-over",1,0)=="limit_day"
    assert st("tpm","tpm-a",8,100)=="reserved"
    assert st("tpm","tpm-b",1,0)=="limit_minute"
    assert st("tpd","tpd-a",5,3)=="reserved"
    assert st("tpd","tpd-b",1,0)=="limit_day"
    assert st("none","nonexistent",1,0)=="unknown_scope"
    # A crashed worker or unknown provider result never releases its ID.
    owner=reserve(c,"unknown","unknown-a",9,4)["owner"]
    assert not finalize(c,"unknown","unknown-a","not-owner","ok",0,0)
    assert finalize(c,"unknown","unknown-a",owner,"unknown")
    assert not finalize(c,"unknown","unknown-a",owner,"ok",0,0)
    assert st("unknown","unknown-a",1,0)=="duplicate"
    assert c.execute("SELECT tokens,state FROM pilot_calls WHERE task='unknown-a'").fetchone()==(13,"unknown")
    fault=reserve(c,"fault","fault-a",7,2)["owner"]
    assert finalize(c,"fault","fault-a",fault,"http_429")
    assert st("fault","fault-b",1,0)=="blocked"
    over=reserve(c,"overrun","over-a",1,0)["owner"]
    assert finalize(c,"overrun","over-a",over,"ok",2,0)
    assert st("overrun","over-b",1,0)=="blocked"
    assert c.execute("SELECT tokens,state FROM pilot_calls WHERE task='over-a'").fetchone()==(2,"overrun")
    print("LEDGER_PASS duplicate_global=1 rpm_reserved=4 rpd_tpm_tpd=pass unknown_retained=pass cooldown=pass overrun=pass no_api=true")

if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("mode",choices=("setup","worker","verify","unavailable"))
    parser.add_argument("--name",choices=("a","b"))
    args=parser.parse_args()
    if args.mode=="unavailable":
        try:
            with connect() as c:
                reserve(c,"duplicate","must-not-be-admitted",1,0)
        except psycopg.OperationalError:
            print("LEDGER_DB_UNAVAILABLE no_admission=true no_api=true")
            sys.exit(0)
        sys.exit("expected an unavailable database")
    with connect() as c:
        if args.mode=="setup":
            setup(c)
            c.execute("CREATE TABLE pilot_workers(name text PRIMARY KEY)")
        elif args.mode=="worker":
            if args.name is None: parser.error("--name required")
            worker(c,args.name)
        else:
            verify(c)
