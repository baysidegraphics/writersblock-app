"""Stage Play presentation helpers; original destination values and key retained."""
class DestinationUI:
    def __init__(self,ui):self.ui=ui
    def __getattr__(self,name):return getattr(self.ui,name)
    def radio(self,label,options,*args,**kwargs):
        formatter=kwargs.get('format_func',str)
        kwargs['format_func']=lambda value:'Skip optional assessment \u2014 Final Manuscript' if str(value).startswith('Skip optional assessment') else formatter(value)
        return self.ui.radio(label,options,*args,**kwargs)
