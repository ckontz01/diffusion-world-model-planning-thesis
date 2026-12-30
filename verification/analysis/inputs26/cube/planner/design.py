"""Cube follow-ups, no additional fitting."""
SIGMAS=(.25,1.,4.)
LEVELS={arm+"_s"+label:i for arm in ("d_act","d_free") for i,label in enumerate(("025","1","4"))}
RANDOM=("randomized","d_act_randomized")
WRONG=("permuted","d_act_perm",*RANDOM)
ARMS=("randomized","d_act_zero","d_act_perm","d_act_randomized",*LEVELS)
PILOT=(("permuted","randomized","d_act_zero"),("d_act","d_act_perm","d_act_randomized"),
       ("d_free",*ARMS[4:7]),ARMS[7:])
def base_arm(name):
    if name.startswith("d_act"):return "d_act"
    if name.startswith("d_free"):return "d_free"
    assert name in ("permuted","randomized")
    return "permuted"
def layout(slot):
    part,i=divmod(slot,10)
    assert 0<=part<18
    start=50*(part//3)
    return ARMS[i],part,6101+part%3,start,start+50
