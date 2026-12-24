"""Version 2 of the silent test (user, 25 Dec 00:50): their 5 picks back in short form, a new part "why Karnataka?" in VI, and what they called not important taken out of V.
Importing this file changes film.P and pictures.PIC in memory; version 1 stays as it was. Sources of every new line: 01 Research/Documents/Why Karnataka - Tamil, language and politics v1.md"""
import film as F, pictures as X
P=F.P; T=F.T
def at(k,a):
    n=[i for i,x in enumerate(P[k]) if x[1] and x[1].startswith(a)]; assert len(n)==1,(k,a,len(n)); return n[0]
def rows(s,L): return [[s,None,1.6] if l=="~" else [s,None,3.2] if l=="~~" else T(s,l) for l in L]
def after(k,a,*L): i=at(k,a); P[k][i+1:i+1]=rows(P[k][i][0],L)
def cut(k,*A):
    for a in A: del P[k][at(k,a)]
def ed(k,a,b): i=at(k,a); P[k][i]=T(P[k][i][0],b)
def pic(k,a,*new):             # replaces the picture that starts at line a with these (none = takes it out)
    L=X.PIC[k]; n=[i for i,x in enumerate(L) if x[0]==a]; assert len(n)==1,(k,a,len(n)); L[n[0]:n[0]+1]=list(new)
def more(k,a,*new):            # adds pictures after the one that starts at a
    L=X.PIC[k]; n=[i for i,x in enumerate(L) if x[0]==a]; assert len(n)==1,(k,a,len(n)); L[n[0]+1:n[0]+1]=list(new)
# II: the demand about Tamil is named in the list
after("II","₹150 a day","And Tamil, as a language of government. In Karnataka.")
# IV: the money that came too late, very short
after("IV","They almost got out","~","28 August. By 1 account in the Assembly, the bail comes through at 4. All it needs is the money.","The judge waits until half past 5. The money isn't there.","~","Bail was the prisoners' own business, the Chief Minister answered. But yes, something had gone wrong that day.","~","The next day, it's too late.")
more("IV","",("28 August","G:court_office*1.5,.5,.8"),("The judge waits","G:court_office*2.0,.78,.8"),("Bail was the","G:press_table"),("The next day","S:jd1"))
# V: less of Nagappa
cut("V","And he hadn't walked","He'd come out near","Years later, he told","Nagappa goes into hiding","Rajkumar's youngest son","But he has a right")
for a in ("And he hadn't","Years later","Nagappa goes","Rajkumar's youngest"): pic("V",a)
pic("V","The police don't",("The police don't","G:file_desk"))
# VI: the corrected count, the new part, Tamil Nadu's fear, the joke, Delhi
ed("VI","By 1 count from 1997","By the task force's count in 1997, his gang had killed 119 people. 64 of them were from Tamil Nadu.")
pic("VI","By 1 count",("By the task","T:119 PEOPLE KILLED|64 FROM TAMIL NADU"))
after("VI","And prisoners.","~","And look who has to answer them. The first 7 are all for Karnataka.","~",
 "And number 3? Tamil, as an additional language of government.","~",
 "That's not a small thing to ask here.","In 1982, Karnataka was on the streets for Kannada, and its place in schools.","It got huge when 1 man joined. Rajkumar.","~",
 "In 1991, only 38 in 100 people in Bengaluru had Kannada as their mother tongue.","That December, over the Cauvery's water, Tamils were attacked. At least 16 people died.","~~",
 "So he takes the face of Kannada. And he asks for Tamil.","~",
 "Not possible, Karnataka's Chief Minister said. Just like Kannada in Tamil Nadu.","~~",
 "So why Karnataka?","He'd given a reason, on the very first cassette.","His brother had died in Karnataka's custody. Of cyanide, it was reported. Poisoned, Veerappan claimed.","~",
 "\"That is why I have arrested this important person now.\"","~~",
 "And why not a Tamil star?","They'd talked about 1, a task force chief wrote later. Rajinikanth. But Rajkumar was at his farm.","~",
 "So was it for the Tamils? He was fighting for 6 crore of them, he told Gopal.","But remember that count. 64 of his dead were from Tamil Nadu.","~",
 "And Veerappan himself? Born in Karnataka. In a Tamil family, right at the border.","~",
 "Was a politician behind him? A lot of them were accused. Nobody ever proved it.","~~")
ed("VI","And that's a language Nedumaran","Rivers. Language. Prisoners. That's a language Nedumaran speaks.")
pic("VI","And that's a",("And look who","states0@.3"),("And number 3","G:office_window"),("That's not a small","G:rally_stage"),("It got huge","G:cinema_front"),("In 1991, only","city@.4"),("That December, over","G:shut_street"),
 ("So he takes","cass@.4"),("Not possible","G:office_window*1.6,.65,.75"),("So why Karnataka","G:border_barrier"),("He'd given a","cass@.8"),("His brother had","jail@.5"),("\"That is why","door@.5"),
 ("And why not a","G:cinema_front*1.7,.52,.3"),("They'd talked","farmn@.6"),("So was it","fire@.6"),("But remember that","T:119 PEOPLE KILLED|64 FROM TAMIL NADU"),("And Veerappan himself","vill@.5"),("Was a politician","G:ballot_box"),("Rivers.","G:desk_magazines*1.5,.8,.5"))
after("VI","The governments did think","And Tamil Nadu put another fear in writing. If he's harmed, Tamils in Karnataka could pay for it.")
more("VI","The governments did",("And Tamil Nadu put","G:shut_street*1.6,.75,.6"))
after("VI","So there's no deal","~","That same day, an opposition leader wants him arrested.","Then don't send me, he answers. Send him.","~","So why not call Delhi?","Delhi's answer comes the next day. Unless both states ask, we can't step in.")
more("VI","So there's",("That same day","G:press_table"),("So why not call","G:delhi_phone"),("Delhi's answer","G:trucks_wait"))
# IX: who asked Delhi, the only time he was caught, why Nagappa
after("IX","Rajkumar's home. So","Karnataka's Chief Minister flies to Delhi, and asks for commandos.","Tamil Nadu's Chief Minister? If it's necessary, he'd said.")
more("IX","",("Karnataka's Chief","G:delhi_phone*1.5,.75,.65"),("Tamil Nadu's Chief","G:trucks_wait*1.4,.4,.7"))
after("IX","The camp's still waiting","~~","Had anyone ever held this man?","Once. In 1986.","~","He'd come to Bengaluru for ammunition, and he was caught. They locked him up in a forest guest house.","~","And then he was gone. He told a hostage he'd paid a policeman ₹1 lakh.","Since then? Nobody.","~~")
more("IX","The camp's still",("Had anyone","G:forest_bungalow"),("He'd come to Beng","G:forest_bungalow*1.5,.55,.5"),("And then he was gone","G:bungalow_open"),("Since then?","G:bungalow_open*2.0,.55,.55"))
after("IX","Then it's cassettes again","~","And why Nagappa? Veerappan blames him for his brother's death. He gives no proof.","~")
more("IX","Then it's",("And why Nag","jail@.4"),("4 of them","cass@.9"))
ed("IX","And in the forest, he writes","And in the forest, Nagappa writes it all down.")
# X: the farm in 1 breath, and the guest house as a callback
after("X","She'd never been to school","He'd even talked about giving it all up, she said. For a farm, far away.")
more("X","She'd never",("He'd even","G:white_horizon"))
ed("X","In 1986, the police had him","In 1986, a guest house couldn't hold him."); pic("X","In 1986",("In 1986","G:bungalow_open"))
for k in P: P[k][:]=F.tidy(P[k])
