"""Version 2 of the silent test: the same builder and commands as build_silent_test_v1.py (plan, grab, sheets, part <Part>, join <out>), with the changes of v2_changes.py."""
import os,sys; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import build_silent_test_v1 as B, v2_changes
B.PARTS=B.H+"/parts2"; B.SHEETS=B.H+"/sheets2"; os.makedirs(B.PARTS,exist_ok=True); os.makedirs(B.SHEETS,exist_ok=True)
if __name__=="__main__": B.main()
