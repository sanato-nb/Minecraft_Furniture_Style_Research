"""Bounded Linux preflight policy; never authorizes production queue."""
import fcntl,json,os,sqlite3,time
from collections import Counter
from contextlib import contextmanager
from pathlib import Path

STOP_SECONDS=35*60
MAX_BATCHES=4
MAX_RETRIES=2
MAX_UNITS=16

class WriterBusy(RuntimeError):
    pass

@contextmanager
def writer_lease(root):
    # Keep the lock inode; unlinking a locked file could create two owners.
    p=Path(root).resolve()/".writer.lock"
    fd=os.open(p,os.O_RDWR|os.O_CREAT|os.O_NOFOLLOW,0o600)
    try:
        try:fcntl.flock(fd,fcntl.LOCK_EX|fcntl.LOCK_NB)
        except BlockingIOError as e:raise WriterBusy("writer lease already owned") from e
        yield
    finally:os.close(fd)

def transient(e):
    # Extended BUSY codes share primary code 5. Never retry arbitrary OperationalError,
    # constraint errors, source/identity mismatches or shared-cache LOCKED.
    return isinstance(e,sqlite3.OperationalError) and getattr(e,"sqlite_errorcode",-1)&255==sqlite3.SQLITE_BUSY

class Policy:
    def __init__(self,log,invocation,started,allowed,*,clock=time.monotonic,pause=time.sleep):
        self.log=Path(log);self.invocation=invocation;self.started=started;self.allowed=set(allowed)
        self.clock=clock;self.pause=pause;self.batches=set();self.attempts=Counter();self.terminal=set()
    def elapsed(self):return self.clock()-self.started
    def event(self,batch,start,end,status,attempt=None,**extra):
        row=dict(invocation=self.invocation,batch=batch,start=start,end=end,status=status,attempt=attempt,elapsed_seconds=round(self.elapsed(),6),**extra)
        with self.log.open("a",encoding="utf-8") as f:
            f.write(json.dumps(row,sort_keys=True,separators=(",",":"),allow_nan=False)+"\n");f.flush();os.fsync(f.fileno())
        return status
    def execute(self,batch,start,end,write):
        if batch not in self.allowed or not (0<=start<end and end-start<=MAX_UNITS):
            return self.event(batch,start,end,"FAIL_POLICY")
        if batch not in self.batches and len(self.batches)>=MAX_BATCHES:
            return self.event(batch,start,end,"STOP_BATCH_LIMIT")
        keys=[(batch,i) for i in range(start,end)]
        while True:
            if self.elapsed()>=STOP_SECONDS:return self.event(batch,start,end,"STOP_DEADLINE")
            if any(k in self.terminal or self.attempts[k]>=1+MAX_RETRIES for k in keys):
                return self.event(batch,start,end,"STOP_TERMINAL_OR_RETRY_LIMIT")
            self.batches.add(batch)
            for k in keys:self.attempts[k]+=1
            n=max(self.attempts[k] for k in keys)
            self.event(batch,start,end,"START",n)
            try:result=write()
            except Exception as e:
                detail=dict(error_type=type(e).__name__,sqlite_code=getattr(e,"sqlite_errorcode",None),message=str(e))
                if not transient(e):
                    self.terminal.update(keys)
                    return self.event(batch,start,end,"FAIL_DETERMINISTIC",n,**detail)
                if n>=1+MAX_RETRIES:
                    self.terminal.update(keys)
                    return self.event(batch,start,end,"HOLD_RETRY_EXHAUSTED",n,**detail)
                self.event(batch,start,end,"RETRY_TRANSIENT",n,**detail)
                self.pause(0.05*n)
                continue
            self.terminal.update(keys)
            return self.event(batch,start,end,"COMMITTED" if result else "REPLAY_NOOP",n)
