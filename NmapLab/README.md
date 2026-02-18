# EvasionIPS - Nmap Firewall Evasion Toolkit

## 🎯 Purpose
Educational toolkit for learning firewall/IDS/IPS evasion techniques using nmap. Designed for:
- **Home Network Testing**: Learn security concepts safely on your own network
- **Bug Bounty Programs**: Use on authorized targets (HackerOne, Bugcrowd, etc.)

## ⚠️ Legal Warning
**ONLY** use on networks you own or have explicit written authorization to test. Unauthorized scanning is illegal in most jurisdictions.

## 🚀 Quick Start

### Your Network Configuration
- **Local IP**: `192.168.2.3`
- **Gateway**: `192.168.2.1`
- **Network**: `192.168.2.0/24`

### Installation
```bash
# No additional dependencies needed - uses standard Python 3
# Requires nmap installed (already detected: v7.95)
```

### Usage Examples

#### Scan Your Home Network
```bash
# Full local network scan with all techniques
python evasion_ips.py -t 192.168.2.0/24 -m local

# Scan specific device (like your router)
python evasion_ips.py -t 192.168.2.1 -m local

# Include slow timing scans (takes longer but more stealthy)
python evasion_ips.py -t 192.168.2.1 -m local --slow
```

#### Bug Bounty / Authorized Remote Scans
```bash
# Scan authorized bug bounty target
python evasion_ips.py -t target.hackerone.com -m remote

# Scan IP range (if authorized)
python evasion_ips.py -t 203.0.113.0/24 -m remote

# Custom output directory
python evasion_ips.py -t api.example.com -m remote -o /path/to/results
```

## 🥷 Evasion Techniques Implemented

### For Internet/Remote (Bug Bounty)
✅ **ACK Scan (-sA)**: Map firewall rules by analyzing responses  
✅ **Decoy Mode (-D)**: Hide your IP among 5 random decoys  
✅ **Source Port 53**: Pretend to be DNS traffic  
✅ **Source Port 88**: Pretend to be Kerberos traffic  
✅ **Fragmentation (-f)**: Split packets into 8-byte chunks  
✅ **Timing T1**: Ultra-slow scanning to avoid IDS thresholds  
✅ **Random Data Length**: Add random bytes to avoid signatures  
✅ **Randomize Hosts**: Scan in random order, not sequential  
✅ **No Ping (-Pn)**: Skip ping, assume host is up  
✅ **Combined Stealth**: Multiple techniques together  

### For Local Network Only
✅ **MAC Spoofing**: Pretend to be Apple/Dell/HP device  
⚠️ *Note: MAC addresses don't traverse routers, so this only works on local LANs*

## 📊 Output Files

Each scan generates:
- **XML output**: `TIMESTAMP_technique.xml` (machine-readable)
- **Text output**: `TIMESTAMP_technique.txt` (human-readable)
- **Summary JSON**: `TIMESTAMP_summary.json` (all results)

## 🎓 Learning Resources

### Understanding Each Technique

1. **ACK Scan**: Sends ACK packets instead of SYN. Stateless firewalls respond differently than stateful ones
2. **Decoys**: Creates noise in firewall logs by using fake source IPs
3. **Source Port Manipulation**: Many legacy firewalls trust ports 53 (DNS) or 88 (Kerberos)
4. **Fragmentation**: Some IDS can't reassemble fragmented packets properly
5. **Timing**: Slower scans stay under IDS connection-rate thresholds

### Bug Bounty Best Practices
- Always scan from VPS, not your home IP
- Use decoy mode to blend your traffic
- Respect rate limits and scope
- Document all findings professionally

## 🔧 Advanced Usage

### Combining with VPS (Recommended for Bug Bounty)
```bash
# SSH into your VPS first
ssh user@your-vps.com

# Then run EvasionIPS from there
python evasion_ips.py -t authorized-target.com -m remote
```

### Parsing Results
```python
import json

# Load summary
with open('results/20260212_094500_summary.json') as f:
    results = json.load(f)

# Check which techniques succeeded
for technique, data in results.items():
    if data.get('success'):
        print(f"✅ {technique} worked!")
```

## 📚 Additional Resources
- [Nmap Official Documentation](https://nmap.org/book/man.html)
- [HackerOne Disclosure Guidelines](https://hackerone.com/disclosure-guidelines)
- [OWASP Testing Guide](https://owasp.org/www-project-web-security-testing-guide/)

## 🤝 Credits
Based on educational materials by @matoruisbig  
Built for security education and authorized penetration testing

## 📝 License
Educational use only. Use responsibly and legally.
