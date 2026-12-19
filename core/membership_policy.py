"""Approved membership rights, independent of funding and API credentials."""
from dataclasses import dataclass

@dataclass(frozen=True)
class Membership:
    name:str
    project_limit:int|None
    revision_limit:int|None
    stages:tuple[int,...]

MEMBERSHIPS={
    'trial':Membership('7-Day Free Trial',1,0,(1,2,3)),
    'developer':Membership('Developer Edition',5,5,(1,2,3,4)),
    'studio':Membership('Studio Edition',None,None,(1,2,3,4,5,6)),
}
