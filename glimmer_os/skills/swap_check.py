import re, subprocess
def swap_used_mb():
    out = subprocess.check_output(['sysctl', 'vm.swapusage'], text=True)
    m = re.search(r'used\s*=\s*([0-9.]+)M', out)
    return float(m.group(1)) if m else 0.0
