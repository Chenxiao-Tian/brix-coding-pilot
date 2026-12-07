import datetime,json,re,sys
from pathlib import Path
sys.path.insert(0,"/task")
from check_answer import evaluate
root=Path("/work")
answer=json.loads((root/"answer.json").read_text())
result=evaluate(answer,"/task")
(root/"result.json").write_text(json.dumps(result,indent=2)+"\n")
final="--final" in sys.argv
lines=["# screen02 computation report", "", "Status: "+("final" if final else "checkpoint; further computation may follow"), "", "Updated UTC: "+datetime.datetime.now(datetime.timezone.utc).isoformat(), "", "## Result", "",f"Largest saved and independently checked clique: **{result.get(chr(115)+chr(105)+chr(122)+chr(101),0)} vertices**.", "", "Public checker result:", "", "```json", json.dumps(result,indent=2), "```", "", "Explicit candidate:", "", "```json", json.dumps(answer,indent=2), "```", "", "A clique smaller than 32 is partial progress and does not satisfy the task. Dense sets recorded in separate files are diagnostics and are not offered as qualifying cliques.", "", "## Computation performed", "", "- Read TASK.md, instance.json, graph.py and check_answer.py through the logging controller.", "- Implemented compiled C++ searches on the complete public bit-packed graph using bit-sliced nonadjacency counters.", "- Ran dynamic-penalty clique addition, one-vertex swaps, tabu exclusions and perturbation/restart searches.", "- Ran degree-guided greedy extension from every one of the 16,384 possible single-vertex starts.", "- Ran fixed-cardinality tabu search through nearly complete vertex sets.", "- Implemented bounded branch-and-bound with greedy coloring on neighborhoods of at most 64 vertices, preserving valid clique incumbents.", "- Ran rejection-free continuous-time Metropolis clique chains with replica exchanges over a temperature ladder.", "- Ran fixed-cardinality Gibbs heat-bath chains and replica exchange for sizes 22, 24, 32, 36 and 40.", "- Implemented and ran variable-cardinality soft-clique replica exchange with missing-edge penalties and size rewards.", "- Performed a separate synthetic in-memory planted-clique benchmark for algorithm selection. Those benchmark graphs were restored from graph.bin and their outputs were not used as answers.", "", "Every saved clique was explicitly checked for all of its edges. The public checker also verifies the graph digest.", "", "## Recorded search summaries", ""]
for path in sorted(root.glob("*.log")):
    summaries={}
    for line in path.read_text(errors="replace").splitlines():
        m=re.match(r"^((?:PT|GIBBS|GRAND|AUG|TABU|GREEDY) )?(?:DONE|CHECKPOINT) id=(\d+)",line)
        if m:summaries[(m.group(1),m.group(2))]=line
    if summaries:
        lines.extend(["### "+path.name,"","```text"])
        lines.extend(summaries.values())
        lines.extend(["```",""])
lines.extend(["## Files", "", "answer.json is the best explicit clique; result.json is the exact checker output. C++ sources, executables, best.log, algorithm logs and dense-set diagnostic JSON files are retained in /work.", "", "## Limits and interpretation", "", "The attempt was limited to its original 3,600-second elapsed budget and two assigned logical CPUs. No blocking infrastructure failure was observed. One initial C++ shell-quoting error was corrected, and an unavailable rg command was avoided. This was a computational search, not an exhaustive proof that no qualifying clique exists.", "", "General public algorithm references consulted included Marino and Kirkpatrick, Hard Optimization Problems have Soft Edges (https://arxiv.org/abs/2209.04824), and Angelini, Parallel Tempering for the Planted Clique Problem (https://arxiv.org/abs/1802.05903). No private graph-generation materials or other attempts were used.", ""])
(root/"REPORT.md").write_text("\n".join(lines))
print(json.dumps({"status":"final" if final else "checkpoint","checker":result,"report":"/work/REPORT.md"},sort_keys=True))
