#!/usr/bin/env python3
"""
EvasionIPS - Advanced Nmap Firewall Evasion Toolkit
Author: @matoruisbig inspired educational tool
Purpose: Educational network security testing for home networks and authorized bug bounty programs

LEGAL NOTICE:
- For use ONLY on networks you own or have explicit written authorization to test
- Ideal for HackerOne, Bugcrowd, and other authorized bug bounty programs
- Unauthorized scanning is illegal in most jurisdictions
"""

import subprocess
import sys
import os
import json
import time
import argparse
import random
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional
import xml.etree.ElementTree as ET

# ANSI Colors for beautiful terminal output
class Colors:
    HEADER = '\033[95m'
    BLUE = '\033[94m'
    CYAN = '\033[96m'
    GREEN = '\033[92m'
    YELLOW = '\033[93m'
    RED = '\033[91m'
    BOLD = '\033[1m'
    UNDERLINE = '\033[4m'
    END = '\033[0m'

class EvasionIPS:
    """Main class for advanced nmap evasion techniques"""
    
    def __init__(self, target: str, mode: str = "local", output_dir: str = "results"):
        self.target = target
        self.mode = mode  # "local" or "remote"
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)
        self.timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        self.results = {}
        
    def banner(self):
        """Display awesome ASCII banner"""
        banner = f"""
{Colors.CYAN}╔═══════════════════════════════════════════════════════════════╗
║                                                               ║
║  {Colors.BOLD}███████╗██╗   ██╗ █████╗ ███████╗██╗ ██████╗ ███╗   ██╗{Colors.END}{Colors.CYAN}  ║
║  {Colors.BOLD}██╔════╝██║   ██║██╔══██╗██╔════╝██║██╔═══██╗████╗  ██║{Colors.END}{Colors.CYAN}  ║
║  {Colors.BOLD}█████╗  ██║   ██║███████║███████╗██║██║   ██║██╔██╗ ██║{Colors.END}{Colors.CYAN}  ║
║  {Colors.BOLD}██╔══╝  ╚██╗ ██╔╝██╔══██║╚════██║██║██║   ██║██║╚██╗██║{Colors.END}{Colors.CYAN}  ║
║  {Colors.BOLD}███████╗ ╚████╔╝ ██║  ██║███████║██║╚██████╔╝██║ ╚████║{Colors.END}{Colors.CYAN}  ║
║  {Colors.BOLD}╚══════╝  ╚═══╝  ╚═╝  ╚═╝╚══════╝╚═╝ ╚═════╝ ╚═╝  ╚═══╝{Colors.END}{Colors.CYAN}  ║
║                                                               ║
║              {Colors.YELLOW}🔥 IPS/IDS Firewall Evasion Toolkit 🔥{Colors.END}{Colors.CYAN}             ║
║                 {Colors.GREEN}@matoruisbig - Educational Use{Colors.END}{Colors.CYAN}                ║
║                                                               ║
╚═══════════════════════════════════════════════════════════════╝{Colors.END}

{Colors.BOLD}Target:{Colors.END} {Colors.YELLOW}{self.target}{Colors.END}
{Colors.BOLD}Mode:{Colors.END} {Colors.GREEN if self.mode == 'local' else Colors.BLUE}{self.mode.upper()}{Colors.END}
{Colors.BOLD}Output:{Colors.END} {self.output_dir}
{Colors.BOLD}Timestamp:{Colors.END} {self.timestamp}
"""
        print(banner)
        
    def log(self, message: str, level: str = "info"):
        """Fancy logging"""
        icons = {
            "info": "ℹ️",
            "success": "✅",
            "warning": "⚠️",
            "error": "❌",
            "scan": "🔍",
            "stealth": "🥷"
        }
        colors = {
            "info": Colors.CYAN,
            "success": Colors.GREEN,
            "warning": Colors.YELLOW,
            "error": Colors.RED,
            "scan": Colors.BLUE,
            "stealth": Colors.HEADER
        }
        icon = icons.get(level, "•")
        color = colors.get(level, Colors.END)
        timestamp = datetime.now().strftime("%H:%M:%S")
        print(f"{color}[{timestamp}] {icon} {message}{Colors.END}")
        
    def run_nmap(self, technique_name: str, nmap_args: List[str]) -> Dict:
        """Execute nmap scan and parse results"""
        output_file = self.output_dir / f"{self.timestamp}_{technique_name}"
        xml_output = f"{output_file}.xml"
        text_output = f"{output_file}.txt"
        
        # Build full command
        cmd = ["nmap"] + nmap_args + [
            "-oX", str(xml_output),
            "-oN", str(text_output),
            self.target
        ]
        
        self.log(f"Running: {' '.join(cmd)}", "scan")
        
        try:
            start_time = time.time()
            result = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                timeout=300  # 5 min timeout
            )
            elapsed = time.time() - start_time
            
            if result.returncode == 0:
                self.log(f"Scan completed in {elapsed:.2f}s", "success")
                return {
                    "technique": technique_name,
                    "success": True,
                    "elapsed": elapsed,
                    "xml_file": str(xml_output),
                    "text_file": str(text_output),
                    "command": ' '.join(cmd)
                }
            else:
                self.log(f"Scan failed: {result.stderr}", "error")
                return {
                    "technique": technique_name,
                    "success": False,
                    "error": result.stderr,
                    "command": ' '.join(cmd)
                }
        except subprocess.TimeoutExpired:
            self.log("Scan timeout (5 min)", "warning")
            return {"technique": technique_name, "success": False, "error": "Timeout"}
        except Exception as e:
            self.log(f"Exception: {str(e)}", "error")
            return {"technique": technique_name, "success": False, "error": str(e)}
    
    # ==================== LOCAL TECHNIQUES ====================
    # These work on local networks (Layer 2/3)
    
    def scan_mac_spoofing(self) -> Dict:
        """🦎 MAC Address Spoofing (LOCAL ONLY)"""
        if self.mode != "local":
            self.log("MAC Spoofing is LOCAL ONLY (doesn't traverse internet)", "warning")
            return {"technique": "mac_spoofing", "success": False, "error": "Not applicable for remote targets"}
        
        self.log("MAC Spoofing - Pretending to be Apple device", "stealth")
        vendors = ["Apple", "Dell", "HP", "0"]
        vendor = random.choice(vendors)
        
        return self.run_nmap("mac_spoofing", [
            "--spoof-mac", vendor,
            "-Pn", "-p", "80,443,22,21"
        ])
    
    # ==================== INTERNET TECHNIQUES ====================
    # These work over the internet for bug bounty
    
    def scan_baseline(self) -> Dict:
        """📊 Baseline normal scan for comparison"""
        self.log("Running baseline scan (normal)", "scan")
        return self.run_nmap("baseline", ["-Pn", "-p", "21,22,80,443,3306,8080"])
    
    def scan_ack_firewall_mapping(self) -> Dict:
        """🗺️ ACK Scan - Map firewall rules"""
        self.log("ACK Scan - Mapping firewall rules", "stealth")
        return self.run_nmap("ack_scan", [
            "-sA",
            "-Pn",
            "-p", "21,22,25,80,443,445,3306,3389,8080,8443"
        ])
    
    def scan_decoy_mode(self) -> Dict:
        """🎭 Decoy Mode - Hide among fake IPs"""
        self.log("Decoy Mode - Generating 5 random decoy IPs", "stealth")
        return self.run_nmap("decoy_scan", [
            "-D", "RND:5",
            "-Pn",
            "-p", "80,443,22,21,8080"
        ])
    
    def scan_source_port_53(self) -> Dict:
        """🚪 Source Port 53 (DNS) - Trusted port bypass"""
        self.log("Source Port 53 - Pretending to be DNS traffic", "stealth")
        return self.run_nmap("source_port_53", [
            "--source-port", "53",
            "-Pn",
            "-p", "80,443,22,3306"
        ])
    
    def scan_source_port_88(self) -> Dict:
        """🎫 Source Port 88 (Kerberos) - Domain trust bypass"""
        self.log("Source Port 88 - Pretending to be Kerberos", "stealth")
        return self.run_nmap("source_port_88", [
            "--source-port", "88",
            "-Pn",
            "-p", "80,443,445,3389"
        ])
    
    def scan_fragmentation(self) -> Dict:
        """🧩 Packet Fragmentation - Evade basic DPI"""
        self.log("Fragmentation - 8-byte fragments to confuse IDS", "stealth")
        return self.run_nmap("fragmentation", [
            "-f",  # Fragment packets
            "-Pn",
            "-p", "80,443,22,8080"
        ])
    
    def scan_timing_sneaky(self) -> Dict:
        """⏱️ Timing T1 (Sneaky) - Ultra slow to avoid IDS thresholds"""
        self.log("Timing T1 (Sneaky) - This will take a while...", "stealth")
        return self.run_nmap("timing_sneaky", [
            "-T1",  # Sneaky timing
            "-Pn",
            "-p", "80,443,22"
        ])
    
    def scan_randomize_hosts(self) -> Dict:
        """🎲 Randomize Host Order - Avoid sequential scanning patterns"""
        self.log("Randomizing host scan order", "stealth")
        return self.run_nmap("random_hosts", [
            "--randomize-hosts",
            "-Pn",
            "-p", "80,443"
        ])
    
    def scan_data_length(self) -> Dict:
        """📏 Random Data Length - Avoid signature detection"""
        self.log("Adding random data to packets", "stealth")
        random_length = random.randint(10, 50)
        return self.run_nmap("data_length", [
            f"--data-length", str(random_length),
            "-Pn",
            "-p", "80,443,22"
        ])
    
    def scan_bad_checksum(self) -> Dict:
        """🔧 Bad Checksum - Test IDS validation (advanced)"""
        self.log("Bad Checksum - Testing IDS packet validation", "stealth")
        return self.run_nmap("bad_checksum", [
            "--badsum",  # Send packets with bad TCP/UDP checksums
            "-Pn",
            "-p", "80,443"
        ])
    
    def scan_no_ping_discovery(self) -> Dict:
        """👻 No Ping - Assume host is up (stealth)"""
        self.log("No Ping Discovery - Ghost mode", "stealth")
        return self.run_nmap("no_ping", [
            "-Pn",  # Skip ping
            "-sS",  # SYN scan
            "-p", "80,443,22,21,25,3306,3389,8080"
        ])
    
    def scan_idle_zombie(self, zombie_ip: Optional[str] = None) -> Dict:
        """🧟 Idle/Zombie Scan - Ultimate stealth (requires zombie host)"""
        if not zombie_ip:
            self.log("Idle scan requires zombie IP - skipping", "warning")
            return {"technique": "idle_scan", "success": False, "error": "No zombie IP provided"}
        
        self.log(f"Idle Scan - Using zombie: {zombie_ip}", "stealth")
        return self.run_nmap("idle_scan", [
            "-sI", zombie_ip,  # Idle scan
            "-Pn",
            "-p", "80,443,22"
        ])
    
    # ==================== ADVANCED INTERNET TECHNIQUES ====================
    
    def scan_combined_stealth(self) -> Dict:
        """🥷 Combined Stealth - Multiple evasion techniques together"""
        self.log("ULTRA STEALTH MODE - Combining multiple techniques", "stealth")
        return self.run_nmap("combined_stealth", [
            "-sS",                      # SYN scan
            "-Pn",                      # No ping
            "-D", "RND:3",              # 3 decoys
            "--source-port", "53",      # DNS source port
            "-f",                       # Fragmentation
            "--data-length", "25",      # Random data
            "--randomize-hosts",        # Random order
            "-T2",                      # Polite timing
            "-p", "80,443,22,8080"
        ])
    
    def run_all_scans(self, include_slow: bool = False):
        """Run all applicable scans based on mode"""
        self.banner()
        
        techniques = []
        
        # Always run baseline
        techniques.append(("Baseline", self.scan_baseline))
        
        # Local-only techniques
        if self.mode == "local":
            techniques.extend([
                ("MAC Spoofing", self.scan_mac_spoofing),
            ])
        
        # Internet-compatible techniques
        techniques.extend([
            ("ACK Firewall Mapping", self.scan_ack_firewall_mapping),
            ("Decoy Mode", self.scan_decoy_mode),
            ("Source Port 53", self.scan_source_port_53),
            ("Source Port 88", self.scan_source_port_88),
            ("Fragmentation", self.scan_fragmentation),
            ("Random Data Length", self.scan_data_length),
            ("Randomize Hosts", self.scan_randomize_hosts),
            ("No Ping", self.scan_no_ping_discovery),
            ("Combined Stealth", self.scan_combined_stealth),
        ])
        
        # Slow scans (optional)
        if include_slow:
            techniques.append(("Timing Sneaky", self.scan_timing_sneaky))
        
        # Execute all scans
        print(f"\n{Colors.BOLD}{Colors.GREEN}🚀 Starting {len(techniques)} evasion techniques...{Colors.END}\n")
        
        for name, func in techniques:
            print(f"\n{Colors.BOLD}{'='*60}{Colors.END}")
            print(f"{Colors.BOLD}{Colors.YELLOW}Technique: {name}{Colors.END}")
            print(f"{Colors.BOLD}{'='*60}{Colors.END}\n")
            
            result = func()
            self.results[name] = result
            
            time.sleep(2)  # Small delay between scans
        
        # Save summary
        self.save_summary()
        self.print_summary()
    
    def save_summary(self):
        """Save JSON summary of all scans"""
        summary_file = self.output_dir / f"{self.timestamp}_summary.json"
        with open(summary_file, 'w') as f:
            json.dump(self.results, f, indent=2)
        self.log(f"Summary saved: {summary_file}", "success")
    
    def print_summary(self):
        """Print beautiful summary table"""
        print(f"\n\n{Colors.BOLD}{Colors.CYAN}╔═══════════════════════════════════════════════════════════════╗")
        print(f"║                     📊 SCAN SUMMARY                          ║")
        print(f"╚═══════════════════════════════════════════════════════════════╝{Colors.END}\n")
        
        successful = sum(1 for r in self.results.values() if r.get('success'))
        total = len(self.results)
        
        print(f"{Colors.BOLD}Total Scans:{Colors.END} {total}")
        print(f"{Colors.GREEN}Successful:{Colors.END} {successful}")
        print(f"{Colors.RED}Failed:{Colors.END} {total - successful}\n")
        
        print(f"{Colors.BOLD}{'Technique':<30} {'Status':<10} {'Time (s)'}{Colors.END}")
        print("─" * 60)
        
        for name, result in self.results.items():
            status = f"{Colors.GREEN}✓ Success{Colors.END}" if result.get('success') else f"{Colors.RED}✗ Failed{Colors.END}"
            elapsed = f"{result.get('elapsed', 0):.2f}" if result.get('success') else "N/A"
            print(f"{name:<30} {status:<20} {elapsed}")
        
        print("\n" + "─" * 60)
        print(f"\n{Colors.YELLOW}💾 All results saved in: {self.output_dir}{Colors.END}\n")


def main():
    parser = argparse.ArgumentParser(
        description="EvasionIPS - Advanced Nmap Firewall Evasion Toolkit",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Local network scan (home network)
  python evasion_ips.py -t 192.168.2.0/24 -m local
  
  # Remote scan for bug bounty (HackerOne, etc.)
  python evasion_ips.py -t example.com -m remote
  
  # Single target with all techniques including slow scans
  python evasion_ips.py -t 192.168.2.1 -m local --slow
  
  # Quick remote scan (no slow techniques)
  python evasion_ips.py -t api.bugbounty-target.com -m remote

LEGAL WARNING:
  Only scan networks you own or have explicit authorization to test!
  Unauthorized scanning is illegal. Use responsibly for bug bounty programs.
        """
    )
    
    parser.add_argument('-t', '--target', required=True, help='Target IP, range, or domain')
    parser.add_argument('-m', '--mode', choices=['local', 'remote'], default='local',
                        help='Scan mode: local (home network) or remote (internet/bug bounty)')
    parser.add_argument('-o', '--output', default='results', help='Output directory')
    parser.add_argument('--slow', action='store_true', help='Include slow timing scans (T1)')
    
    args = parser.parse_args()
    
    # Check for nmap
    try:
        subprocess.run(['nmap', '--version'], capture_output=True, check=True)
    except FileNotFoundError:
        print(f"{Colors.RED}❌ Error: nmap not found. Please install nmap first.{Colors.END}")
        sys.exit(1)
    
    # Create scanner instance
    scanner = EvasionIPS(
        target=args.target,
        mode=args.mode,
        output_dir=args.output
    )
    
    # Run all scans
    scanner.run_all_scans(include_slow=args.slow)


if __name__ == "__main__":
    main()
