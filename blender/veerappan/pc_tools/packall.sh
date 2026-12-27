# safe, packed copies of the scenes in renders/ (no rendering)
S=C:/Users/ACV/AppData/Local/Temp/claude/s/730003595288/scratchpad; M=C:/Users/ACV/Documents/ACV-CLAUDE-Tools/motion/blender/veerappan; R=$M/renders; B="/c/Program Files/Blender Foundation/Blender 5.3/blender.exe"
p() { [ -e "$R/$2.blend" ] && { echo "$2 exists, skipped"; return; }; [ -e "$S/st/hd/$1.blend" ] || { echo "$1 not built yet"; return; }; "$B" -b "$S/st/hd/$1.blend" -y --python $S/heli/pack.py -- $R/$2.blend < /dev/null 2>&1 | grep -E "LEFT|Error" | sed "s/^/$2 /"; }
p C08n CH05_S08_lantern_v3 & p C09n CH05_S09_search_v2 & p C01 CH05_S01_camp-night_v1 & p C08 CH05_S08_lantern_v1 & p C09 CH05_S09_search_v1 & p G12 CH05_S12_gopinatham-roofs_v1 & wait
p G13 CH05_S13_tap_v1 & p G16 CH05_S16_track-hills_v1 & p DVI_A CH06_A_desk_v1 & p DVI_G CH06_G_desk-day_v1 & wait
p S12 CH04_S12_stream_v1 & p DVIII_A CH08_A_slips_v1 & p DVIII_B CH08_B_form_v1 & p DVIII_C CH08_C_court-office_v1 & p DVIII_G CH08_G_list_v1 & p DXII_F CH12_F_two-stacks_v1 & wait
