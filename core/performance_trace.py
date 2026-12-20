"""Request-local timings only: never records prompts, identifiers or credentials."""
from contextvars import ContextVar
from functools import wraps
from contextlib import contextmanager
import time,json
_trace=ContextVar('wbs_performance_trace',default=None)

def begin():
    now=time.perf_counter();_trace.set({'start':now,'last':now,'phases_ms':{},'calls':{},'elapsed_ms':{},'finished':False})

def mark(name):
    trace=_trace.get()
    if trace is not None:
        now=time.perf_counter();trace['phases_ms'][name]=round((now-trace['last'])*1000,1);trace['last']=now

@contextmanager
def span(name):
    trace=_trace.get();start=time.perf_counter()
    try:yield
    finally:
        if trace is not None:
            trace['calls'][name]=trace['calls'].get(name,0)+1
            trace['elapsed_ms'][name]=round(trace['elapsed_ms'].get(name,0)+(time.perf_counter()-start)*1000,1)

def timed(name):
    def decorate(function):
        @wraps(function)
        def wrapped(*args,**kwargs):
            with span(name):return function(*args,**kwargs)
        return wrapped
    return decorate

def finish(namespace):
    trace=_trace.get()
    if trace is None or trace['finished']:return
    mark('screen_body');trace['finished']=True
    result={key:trace[key] for key in ('phases_ms','calls','elapsed_ms')}
    result['total_server_ms']=round((time.perf_counter()-trace['start'])*1000,1)
    print('WBS_PERFORMANCE '+json.dumps(result,separators=(',',':')))
    st=namespace['st']
    if str(st.query_params.get('wbs_perf',''))=='1':
        with st.sidebar.expander('Performance timing',expanded=False):
            st.caption('Server timing for this screen. Query totals include their ownership checks. No account details, keys or writing are recorded.')
            st.json(result)
