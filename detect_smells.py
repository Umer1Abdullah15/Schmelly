#!/usr/bin/env python3
"""
detect_smells.py

Improved Code Smell Detector (Python) for Assignment 2.

Detects:
 - LongMethod
 - GodClass
 - DuplicatedCode (improved: exact text duplicates + structural duplicates that differ only by variable/literal names)
 - LargeParameterList
 - MagicNumbers (honors ignore list from config properly)
 - FeatureEnvy

Usage examples:
  python detect_smells.py --files bank_portal_smelly.py
  python detect_smells.py --dir ./src --config config.yaml
  python detect_smells.py --files file.py --only LongMethod,DuplicatedCode
  python detect_smells.py --files file.py --exclude MagicNumbers

Precedence:
 CLI (--only / --exclude) overrides config.yaml.
 If neither CLI nor config provided, all enabled in config run.
"""
import argparse
import ast
import copy
import os
import json
import re
from collections import defaultdict, Counter
from typing import List, Dict, Tuple

# --------------------------
# Smell names & defaults
# --------------------------
SMELL_NAMES = [
    "LongMethod",
    "GodClass",
    "DuplicatedCode",
    "LargeParameterList",
    "MagicNumbers",
    "FeatureEnvy"
]

DEFAULTS = {
    "LongMethod": {"max_lines": 30, "max_branches": 6},
    "GodClass": {"max_methods": 10, "max_fields": 12, "max_lines": 300},
    "DuplicatedCode": {"min_sequence": 3},
    "LargeParameterList": {"max_params": 5},
    "MagicNumbers": {"ignore": [0, 1, -1]},
    "FeatureEnvy": {"min_external_accesses": 3}
}

# --------------------------
# Config reader (supports simple lists like [1,2,3])
# --------------------------
def parse_simple_value(val: str):
    """Parse a YAML-ish scalar string into Python types (int/float/bool/list/str)."""
    if val is None:
        return None
    v = val.strip()
    if v == "":
        return ""
    # boolean
    if v.lower() in ("true", "false"):
        return v.lower() == "true"
    # list in [a, b, c] form
    if v.startswith("[") and v.endswith("]"):
        inner = v[1:-1].strip()
        if inner == "":
            return []
        parts = [p.strip() for p in inner.split(",")]
        out = []
        for p in parts:
            # try int/float, else string
            try:
                out.append(int(p))
                continue
            except Exception:
                pass
            try:
                out.append(float(p))
                continue
            except Exception:
                pass
            # strip quotes
            if (p.startswith('"') and p.endswith('"')) or (p.startswith("'") and p.endswith("'")):
                out.append(p[1:-1])
            else:
                out.append(p)
        return out
    # numeric
    try:
        return int(v)
    except Exception:
        pass
    try:
        return float(v)
    except Exception:
        pass
    # string fallback
    # strip surrounding quotes
    if (v.startswith("'") and v.endswith("'")) or (v.startswith('"') and v.endswith('"')):
        return v[1:-1]
    return v

def read_simple_yaml(path: str) -> Dict:
    """
    Minimal YAML-ish parser for simple key: value pairs and nested keys by indentation.
    Supports:
      Key: value
      Key2:
        subkey: value
      ListKey: [1, 2, 3]
    """
    if not os.path.exists(path):
        return {}
    cfg = {}
    with open(path, "r", encoding="utf-8") as f:
        lines = [ln.rstrip("\n") for ln in f]
    current = None
    for ln in lines:
        raw = ln
        s = ln.strip()
        if s == "" or s.startswith("#"):
            continue
        
        # Check if line is indented (nested)
        is_indented = ln.startswith("  ") or ln.startswith("\t")
        
        if ":" in s:
            key, val = s.split(":", 1)
            key = key.strip()
            val = val.strip()
            
            if is_indented and current:
                # This is a nested key under current
                cfg[current][key] = parse_simple_value(val)
            elif val == "":
                # Top-level key with no value - start nested block
                current = key
                cfg.setdefault(current, {})
            else:
                # Top-level key with value
                cfg[key] = parse_simple_value(val)
                current = None
    return cfg

def read_config(path: str) -> Dict:
    cfg = read_simple_yaml(path)
    normalized = {}
    for name in SMELL_NAMES:
        entry = cfg.get(name, {})
        if isinstance(entry, dict):
            # ensure 'enabled' present
            e = dict(entry)
            if "enabled" not in e:
                e["enabled"] = True
            normalized[name] = e
        elif isinstance(entry, bool):
            normalized[name] = {"enabled": entry}
        elif entry == "":
            normalized[name] = {"enabled": True}
        else:
            # not present -> default behavior (enabled)
            normalized[name] = {"enabled": True}
    return normalized

# --------------------------
# Helpers for numeric ignores
# --------------------------
def is_numeric(value):
    return isinstance(value, (int, float))

def numeric_equal(a, b, tol=1e-9):
    try:
        return abs(float(a) - float(b)) <= tol
    except Exception:
        return False

def value_in_ignore_list(val, ignore_list):
    """Check if a numeric or string value should be ignored based on config.yaml."""
    if not ignore_list:
        return False

    # Normalize to numeric where possible
    for ign in ignore_list:
        try:
            if abs(float(val) - float(ign)) < 1e-9:
                return True
        except Exception:
            # non-numeric comparison fallback
            if str(val) == str(ign):
                return True
    return False

# --------------------------
# Detectors
# --------------------------

def detect_long_methods(source: str, tree: ast.AST, filename: str, thresholds) -> List[Dict]:
    results = []
    max_lines = thresholds.get("max_lines", DEFAULTS["LongMethod"]["max_lines"])
    max_branches = thresholds.get("max_branches", DEFAULTS["LongMethod"]["max_branches"])
    class FuncVisitor(ast.NodeVisitor):
        def visit_FunctionDef(self, node):
            try:
                start = node.lineno
                end = node.end_lineno
            except AttributeError:
                start = node.lineno
                end = node.body[-1].lineno if node.body else node.lineno
            length = end - start + 1
            branch_counter = 0
            for n in ast.walk(node):
                if isinstance(n, (ast.If, ast.For, ast.While, ast.Try, ast.With)):
                    branch_counter += 1
                if isinstance(n, ast.BoolOp):
                    branch_counter += len(n.values) - 1
            if length >= max_lines or branch_counter >= max_branches:
                results.append({
                    "smell": "LongMethod",
                    "file": filename,
                    "start": start,
                    "end": end,
                    "message": f"Function '{node.name}' is long ({length} lines) or complex ({branch_counter} branches). Thresholds: lines>={max_lines}|branches>={max_branches}"
                })
            self.generic_visit(node)
    FuncVisitor().visit(tree)
    return results

def detect_god_class(source: str, tree: ast.AST, filename: str, thresholds) -> List[Dict]:
    results = []
    max_methods = thresholds.get("max_methods", DEFAULTS["GodClass"]["max_methods"])
    max_fields = thresholds.get("max_fields", DEFAULTS["GodClass"]["max_fields"])
    max_lines = thresholds.get("max_lines", DEFAULTS["GodClass"]["max_lines"])
    class ClassVisitor(ast.NodeVisitor):
        def visit_ClassDef(self, node):
            method_count = sum(1 for n in node.body if isinstance(n, ast.FunctionDef))
            field_count = sum(len(n.targets) for n in node.body if isinstance(n, ast.Assign))
            try:
                start = node.lineno
                end = node.end_lineno
            except AttributeError:
                start = node.lineno
                end = node.body[-1].lineno if node.body else node.lineno
            length = end - start + 1
            if method_count >= max_methods or field_count >= max_fields or length >= max_lines:
                results.append({
                    "smell": "GodClass",
                    "file": filename,
                    "start": start,
                    "end": end,
                    "message": f"Class '{node.name}' looks like a God Class: methods={method_count}, fields~={field_count}, lines={length}. Thresholds: methods>={max_methods}, fields>={max_fields}, lines>={max_lines}"
                })
            self.generic_visit(node)
    ClassVisitor().visit(tree)
    return results

def detect_magic_numbers(source: str, tree: ast.AST, filename: str, thresholds) -> List[Dict]:
    """
    Detect numeric literals that are not defined constants or explicitly ignored in config.yaml.
    """
    results = []
    ignore = thresholds.get("ignore", DEFAULTS["MagicNumbers"]["ignore"])

    # Ensure ignore list is properly parsed as a list
    if not isinstance(ignore, list):
        if isinstance(ignore, str):
            # Try to parse string representation of list
            try:
                ignore = parse_simple_value(ignore)
            except:
                ignore = []
        else:
            ignore = [ignore]
    
    # Convert all ignore values to numeric types for comparison
    numeric_ignore = []
    for item in ignore:
        try:
            numeric_ignore.append(float(item))
        except:
            pass

    # Attach parent pointers for context detection
    for node in ast.walk(tree):
        for child in ast.iter_child_nodes(node):
            child.parent = node

    class NumVisitor(ast.NodeVisitor):
        def visit_Constant(self, node: ast.Constant):
            if isinstance(node.value, (int, float)):
                val = float(node.value)
                
                # Check if value is in ignore list
                if any(abs(val - ign) < 1e-9 for ign in numeric_ignore):
                    return  # skip ignored numbers

                # Skip if assigned to uppercase constants
                parent = getattr(node, "parent", None)
                if isinstance(parent, ast.Assign):
                    for target in parent.targets:
                        if isinstance(target, ast.Name) and target.id.isupper():
                            return

                results.append({
                    "smell": "MagicNumbers",
                    "file": filename,
                    "start": getattr(node, "lineno", None),
                    "end": getattr(node, "lineno", None),
                    "message": f"Magic number literal found: {node.value}"
                })
            self.generic_visit(node)

        # Backward compatibility for old AST nodes
        def visit_Num(self, node):
            try:
                self.visit_Constant(node)
            except Exception:
                pass

    NumVisitor().visit(tree)

    # Deduplicate by (line, message)
    seen = set()
    filtered = []
    for r in results:
        key = (r["start"], r["message"])
        if key in seen:
            continue
        seen.add(key)
        filtered.append(r)
    return filtered


def detect_large_parameter_list(source: str, tree: ast.AST, filename: str, thresholds) -> List[Dict]:
    results = []
    max_params = thresholds.get("max_params", DEFAULTS["LargeParameterList"]["max_params"])
    class ParamVisitor(ast.NodeVisitor):
        def visit_FunctionDef(self, node):
            total = len(node.args.args) + (1 if node.args.vararg else 0) + (len(getattr(node.args, "kwonlyargs", [])) if hasattr(node.args, "kwonlyargs") else 0)
            if total > max_params:
                results.append({
                    "smell": "LargeParameterList",
                    "file": filename,
                    "start": getattr(node, "lineno", None),
                    "end": getattr(node, "end_lineno", getattr(node, "lineno", None)),
                    "message": f"Function '{node.name}' has {total} parameters (> {max_params})."
                })
            self.generic_visit(node)
    ParamVisitor().visit(tree)
    return results

# --------------------------
# Improved Duplicated Code detection
#  - exact text-based blocks (previous approach)
#  - structural AST-based blocks where Names and Constants are normalized,
#    so code that is identical except for variable names/literals will be found.
# --------------------------
def normalize_stmt_ast(stmt: ast.AST):
    """
    Return a normalized AST dump of a statement where:
     - all Name nodes replaced with VAR
     - all numeric constants replaced with NUM
     - all string constants replaced with STR
     - attribute base objects replaced similarly but attribute names preserved
    This makes structurally similar code match.
    """
    class Normalizer(ast.NodeTransformer):
        def visit_Name(self, node):
            return ast.copy_location(ast.Name(id="VAR", ctx=node.ctx), node)

        def visit_Attribute(self, node):
            # normalize the value but keep the attribute name
            node.value = self.visit(node.value)
            return node

        def visit_Constant(self, node):
            if isinstance(node.value, (int, float, complex)):
                return ast.copy_location(ast.Constant(value="NUM"), node)
            if isinstance(node.value, str):
                return ast.copy_location(ast.Constant(value="STR"), node)
            return ast.copy_location(ast.Constant(value="CONST"), node)

        # Compatibility for Python <3.8
        def visit_Num(self, node):
            return ast.copy_location(ast.Constant(value="NUM"), node)

        def visit_Str(self, node):
            return ast.copy_location(ast.Constant(value="STR"), node)

    try:
        # try to make a clean dump directly
        normal = Normalizer().visit(ast.fix_missing_locations(stmt))
    except Exception:
        try:
            stmt_copy = ast.fix_missing_locations(copy.deepcopy(stmt))
            normal = Normalizer().visit(stmt_copy)
        except Exception:
            return ast.dump(stmt, include_attributes=False)

    try:
        return ast.dump(normal, include_attributes=False)
    except Exception:
        return str(normal)


def detect_duplicated_code(source: str, filename: str, thresholds) -> List[Dict]:
    results = []
    min_seq = thresholds.get("min_sequence", DEFAULTS["DuplicatedCode"]["min_sequence"])
    
    # --- Structural AST-based detection (more robust) ---
    try:
        tree = ast.parse(source)
    except Exception:
        return results
    
    def collect_statements(body_list):
        stmts = []
        for node in body_list:
            if isinstance(node, ast.stmt):
                stmts.append(node)
        return stmts
    
    signature_map = defaultdict(list)
    
    # Collect from module body
    module_body = collect_statements(tree.body)
    for i in range(0, len(module_body) - min_seq + 1):
        window = module_body[i:i + min_seq]
        sig = tuple(normalize_stmt_ast(stmt) for stmt in window)
        signature_map[sig].append(("module", i, window))
    
    # Collect from functions and classes
    for node in ast.walk(tree):
        if isinstance(node, ast.FunctionDef):
            body = collect_statements(node.body)
            for i in range(0, len(body) - min_seq + 1):
                window = body[i:i + min_seq]
                sig = tuple(normalize_stmt_ast(stmt) for stmt in window)
                signature_map[sig].append((f"func:{node.name}", i, window))
        elif isinstance(node, ast.ClassDef):
            body = collect_statements(node.body)
            for i in range(0, len(body) - min_seq + 1):
                window = body[i:i + min_seq]
                sig = tuple(normalize_stmt_ast(stmt) for stmt in window)
                signature_map[sig].append((f"class:{node.name}", i, window))
    
    # Report duplicates with deduplication
    reported_ranges = set()
    
    for sig, occurrences in signature_map.items():
        if len(occurrences) >= 2:
            # Sort by line number to report in order
            sorted_occs = []
            for occ in occurrences:
                kind, idx, window = occ
                start = getattr(window[0], "lineno", None)
                end = getattr(window[-1], "end_lineno", getattr(window[-1], "lineno", None))
                if start is not None:
                    sorted_occs.append((start, end, kind))
            
            sorted_occs.sort()
            
            # Only report the first occurrence of each duplicate group
            if sorted_occs:
                start, end, kind = sorted_occs[0]
                
                # Check if this range overlaps with already reported ranges
                overlaps = False
                for (r_start, r_end) in reported_ranges:
                    # Check for overlap: ranges overlap if one starts before the other ends
                    if not (end < r_start or start > r_end):
                        overlaps = True
                        break
                
                if not overlaps:
                    reported_ranges.add((start, end))
                    results.append({
                        "smell": "DuplicatedCode",
                        "file": filename,
                        "start": start,
                        "end": end,
                        "message": f"Duplicated block of {min_seq} statements (found {len(sorted_occs)} similar occurrences in code)."
                    })
    
    return results
    # helper to collect statement nodes list from a body (module body, function body, class body)
    def collect_statements(body_list):
        stmts = []
        for node in body_list:
            if isinstance(node, ast.stmt):
                stmts.append(node)
        return stmts
    # collect windows and normalize
    signature_map = defaultdict(list)
    # check module-level body
    module_body = collect_statements(tree.body)
    for i in range(0, len(module_body) - min_seq + 1):
        window = module_body[i:i + min_seq]
        sig = tuple(normalize_stmt_ast(stmt) for stmt in window)
        signature_map[sig].append(("module", i, window))
    # check each function and class method body
    for node in ast.walk(tree):
        if isinstance(node, ast.FunctionDef):
            body = collect_statements(node.body)
            for i in range(0, len(body) - min_seq + 1):
                window = body[i:i + min_seq]
                sig = tuple(normalize_stmt_ast(stmt) for stmt in window)
                signature_map[sig].append((f"func:{node.name}", i, window))
        elif isinstance(node, ast.ClassDef):
            # include class-level direct statements (rare) and methods processed above
            body = collect_statements(node.body)
            for i in range(0, len(body) - min_seq + 1):
                window = body[i:i + min_seq]
                sig = tuple(normalize_stmt_ast(stmt) for stmt in window)
                signature_map[sig].append((f"class:{node.name}", i, window))
    # report any signature that appears in >=2 different places
    for sig, occurrences in signature_map.items():
        if len(occurrences) >= 2:
            # For each occurrence, try to map to line numbers using first node in window
            for occ in occurrences:
                kind, idx, window = occ
                first_node = window[0]
                start = getattr(first_node, "lineno", None)
                end = getattr(window[-1], "end_lineno", getattr(window[-1], "lineno", None))
                if start is None:
                    # fallback to approximate by finding the source text of first node
                    continue
                results.append({
                    "smell": "DuplicatedCode",
                    "file": filename,
                    "start": start,
                    "end": end,
                    "message": f"Structurally duplicated block of {min_seq} statements detected in {kind} (similar structure, different variable names/literals)."
                })
    # Deduplicate overlapping identical reports by (start,end,message)
    seen = set()
    filtered = []
    for r in results:
        key = (r["start"], r["end"], r["message"])
        if key in seen:
            continue
        seen.add(key)
        filtered.append(r)
    return filtered

def detect_feature_envy(source: str, tree: ast.AST, filename: str, thresholds) -> List[Dict]:
    results = []
    min_externals = thresholds.get("min_external_accesses", DEFAULTS["FeatureEnvy"]["min_external_accesses"])
    
    class MethodVisitor(ast.NodeVisitor):
        def visit_FunctionDef(self, node):
            self_access = 0
            other_access = Counter()
            for n in ast.walk(node):
                if isinstance(n, ast.Attribute):
                    if isinstance(n.value, ast.Name):
                        if n.value.id == "self":
                            self_access += 1
                        else:
                            other_access[n.value.id] += 1
                    elif isinstance(n.value, ast.Attribute):
                        v = n.value
                        while isinstance(v, ast.Attribute):
                            v = v.value
                        if isinstance(v, ast.Name) and v.id != "self":
                            other_access[v.id] += 1
            total_other = sum(other_access.values())
            
            # Feature Envy: difference between external and self accesses >= threshold
            difference = total_other - self_access
            if difference >= min_externals:
                results.append({
                    "smell": "FeatureEnvy",
                    "file": filename,
                    "start": getattr(node, "lineno", None),
                    "end": getattr(node, "end_lineno", getattr(node, "lineno", None)),
                    "message": f"Method '{node.name}' accesses other objects' attributes {total_other} times vs self {self_access}. Suspected Feature Envy (threshold: {min_externals})."
                })
            self.generic_visit(node)
    MethodVisitor().visit(tree)
    return results

# --------------------------
# Runner / CLI / glue
# --------------------------
def analyze_file(path: str, active_smells: List[str], thresholds_map: Dict) -> List[Dict]:
    findings = []
    try:
        with open(path, "r", encoding="utf-8") as f:
            source = f.read()
    except Exception as e:
        return [{"smell":"Error","file":path,"start":None,"end":None,"message":f"Failed to read file: {e}"}]
    try:
        tree = ast.parse(source)
    except Exception as e:
        return [{"smell":"Error","file":path,"start":None,"end":None,"message":f"Failed to parse AST: {e}"}]
    if "LongMethod" in active_smells:
        findings += detect_long_methods(source, tree, path, thresholds_map.get("LongMethod", {}))
    if "GodClass" in active_smells:
        findings += detect_god_class(source, tree, path, thresholds_map.get("GodClass", {}))
    if "DuplicatedCode" in active_smells:
        findings += detect_duplicated_code(source, path, thresholds_map.get("DuplicatedCode", {}))
    if "LargeParameterList" in active_smells:
        findings += detect_large_parameter_list(source, tree, path, thresholds_map.get("LargeParameterList", {}))
    if "MagicNumbers" in active_smells:
        findings += detect_magic_numbers(source, tree, path, thresholds_map.get("MagicNumbers", {}))
    if "FeatureEnvy" in active_smells:
        findings += detect_feature_envy(source, tree, path, thresholds_map.get("FeatureEnvy", {}))
    return findings

def merge_thresholds(config_map: Dict) -> Dict:
    thresholds_map = {}
    for smell in SMELL_NAMES:
        thresholds_map[smell] = {}
        cfg = config_map.get(smell, {})
        if isinstance(cfg, dict):
            for k, v in cfg.items():
                if k == "enabled":
                    continue
                thresholds_map[smell][k] = v
    
    # # Debug: print MagicNumbers ignore list
    # if "MagicNumbers" in thresholds_map:
    #     print(f"DEBUG: MagicNumbers ignore list: {thresholds_map['MagicNumbers'].get('ignore')}")
    #     print(f"DEBUG: Type: {type(thresholds_map['MagicNumbers'].get('ignore'))}")
    
    return thresholds_map

def list_py_files_from_dir(d: str) -> List[str]:
    files = []
    for root, _, filenames in os.walk(d):
        for fn in filenames:
            if fn.endswith(".py"):
                files.append(os.path.join(root, fn))
    return files

def main():
    ap = argparse.ArgumentParser(description="Improved Code Smell Detector for Assignment")
    group = ap.add_mutually_exclusive_group(required=True)
    group.add_argument("--files", nargs="+", help="One or more python source files to analyze")
    group.add_argument("--dir", help="Directory to recursively search for .py files")
    ap.add_argument("--config", help="Path to config.yaml (optional). CLI flags override config.", default="config.yaml")
    ap.add_argument("--only", help="Comma-separated list of smells to run (overrides config enabled).")
    ap.add_argument("--exclude", help="Comma-separated list of smells to exclude (overrides config enabled).")
    ap.add_argument("--save", help="Save JSON report to this path", default="smell_report.json")
    ap.add_argument("--short", action="store_true", help="Short report (print summary only)")
    args = ap.parse_args()

    # Resolve file list
    files = []
    if args.files:
        for f in args.files:
            if os.path.isdir(f):
                files += list_py_files_from_dir(f)
            else:
                files.append(f)
    elif args.dir:
        files = list_py_files_from_dir(args.dir)

    files = [os.path.abspath(f) for f in files if f.endswith(".py") and os.path.exists(f)]
    if not files:
        print("No python files found to analyze.")
        return

    # Read config
    if args.config and not os.path.exists(args.config):
        print(f"Warning: Config file '{args.config}' not found. Using default thresholds.")
        config_map = {}
    else:
        config_map = read_config(args.config) if args.config else {}
    thresholds_map = merge_thresholds(config_map)

    # Determine active smells
    enabled_by_config = [s for s in SMELL_NAMES if (config_map.get(s, {}).get("enabled", True) if config_map else True)]
    active_smells = set(enabled_by_config)

    # CLI overrides
    if args.only:
        pick = [x.strip() for x in args.only.split(",") if x.strip()]
        active_smells = set([p for p in pick if p in SMELL_NAMES])
    if args.exclude:
        remove = [x.strip() for x in args.exclude.split(",") if x.strip()]
        for r in remove:
            active_smells.discard(r)

    if not active_smells:
        print("No smells selected to run. Exiting.")
        return

    print("Active smells to evaluate:", ", ".join(sorted(active_smells)))
    all_findings = []
    for f in files:
        print("Analyzing:", f)
        findings = analyze_file(f, active_smells, thresholds_map)
        all_findings.extend(findings)

    # Summarize
    by_smell = defaultdict(int)
    for r in all_findings:
        by_smell[r.get("smell")] += 1

    if args.short:
        print("\nSummary:")
        for k in sorted(list(active_smells)):
            print(f"  {k}: {by_smell.get(k,0)} findings")
    else:
        print("\nDetailed Findings:")
        for r in all_findings:
            print(f"- [{r['smell']}] {r['file']}:{r.get('start')} - {r.get('end')} -> {r['message']}")

    # Save report with thresholds
    report = {
        "files": files, 
        "active_smells": list(active_smells),
        "thresholds_used": thresholds_map,  # ADD THIS
        "findings": all_findings,
        "summary": {smell: by_smell.get(smell, 0) for smell in sorted(active_smells)}
    }
    
    try:
        with open(args.save, "w", encoding="utf-8") as f:
            json.dump(report, f, indent=2)
        print("\nSaved report to", args.save)
    except Exception as e:
        print("Failed to save report:", e)

if __name__ == "__main__":
    main()
