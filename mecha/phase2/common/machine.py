"""Phase 2 loader: the machine comes only from 00_master/params.yaml."""
import sys,copy,pathlib; ROOT=pathlib.Path(__file__).resolve().parents[2]; sys.path.insert(0,str(ROOT/'phase1/common')); sys.dont_write_bytecode=True
import firstpass as f
P=f.P; ST=P['structure_common']; M=lambda: copy.deepcopy(P['machine'])
