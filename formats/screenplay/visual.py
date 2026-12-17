"""Screenplay presentation adapter; delegates every original control and action."""

class VisualUI:
    def __init__(self,ui,stage,formatter):
        self.ui=ui;self.stage=stage;self.formatter=formatter
        self.identity='';self.group=None;self.phase=None
        self.destination=None;self.review_main=None
    def __getattr__(self,name):return getattr(self.ui,name)
    def finish(self):
        if self.group is not None:
            self.group.__exit__(None,None,None);self.group=None
    def section(self,name):
        if self.phase==name:return
        self.finish();self.phase=name
        self.group=self.ui.container(key='wbs_screenplay_'+name,border=False)
        self.group.__enter__()
    def columns(self,spec,*args,**kwargs):
        columns=self.ui.columns(spec,*args,**kwargs)
        if self.stage==4 and self.review_main is None and isinstance(spec,(list,tuple)) and list(spec)==[2.65,1.15]:
            self.review_main=columns[0]
        return columns
    def radio(self,label,options,*args,**kwargs):
        if self.stage==4 and label=='After editorial approval and save:':
            # The original call's return is unused. Keep the native option values
            # and widget key; render this same selector just before the footer.
            self.destination=(label,options,args,dict(kwargs))
            return self.session_state.get(kwargs.get('key'),options[kwargs.get('index',0)])
        return self.ui.radio(label,options,*args,**kwargs)
    def render_destination(self):
        if self.destination is None:return
        from contextlib import nullcontext
        label,options,args,kwargs=self.destination;self.destination=None
        original_format=kwargs.get('format_func',str)
        kwargs['format_func']=lambda option: 'Skip optional assessment — Final Manuscript' if str(option).startswith('Skip optional assessment') else original_format(option)
        with self.review_main if self.review_main is not None else nullcontext():
            with self.ui.container(key='wbs_screenplay_review_destination',border=False):
                self.ui.radio(label,options,*args,**kwargs)
    def container(self,*args,**kwargs):
        if self.stage==4 and kwargs.get('key')=='wbs_format_visual_toolbar':
            self.finish()
            self.render_destination()
        return self.ui.container(*args,**kwargs)
    def markdown(self,body,*args,**kwargs):
        text=str(body)
        if 'class="wbs-stage-project-identity"' in text:
            self.identity=text.split('>',1)[1].rsplit('</div>',1)[0]
            return None
        if self.stage==4 and text==str(self.session_state.get('project_integrity_report') or '') and text.strip():
            return self.ui.markdown(self.formatter(text),unsafe_allow_html=True)
        result=self.ui.markdown(body,*args,**kwargs)
        if self.stage!=1 and self.identity and 'class="wbs-short-story-stage-banner"' in text:
            self.ui.markdown('<div class="wbs-screenplay-master-identity">'+self.identity+'</div>',unsafe_allow_html=True)
        return result
    def selectbox(self,label,*args,**kwargs):
        if self.stage==5 and label=='Saved assessment reports':self.section('assessment_section')
        return self.ui.selectbox(label,*args,**kwargs)
    def subheader(self,body,*args,**kwargs):
        if self.stage==5 and str(body)=='📋 Optional Publisher Submission Checklist':self.section('checklist_section')
        return self.ui.subheader(body,*args,**kwargs)
    def caption(self,body,*args,**kwargs):
        if self.stage==5 and str(body).startswith('Screenplay · Optional assessment'):return None
        if self.stage==5 and self.group is not None:
            from html import escape
            return self.ui.markdown('<div class="wbs-screenplay-report-note">'+escape(str(body))+'</div>',unsafe_allow_html=True)
        return self.ui.caption(body,*args,**kwargs)
    def button(self,label,*args,**kwargs):
        if self.stage==4 and label=='Run Project Integrity Report':self.section('integrity_section')
        if self.stage==5 and label=='Generate And Save Publisher Assessment':self.finish()
        return self.ui.button(label,*args,**kwargs)
