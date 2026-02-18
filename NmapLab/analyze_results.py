#!/usr/bin/env python3
"""
Results Analyzer for EvasionIPS
Parses nmap XML output and generates beautiful comparison reports
"""

import xml.etree.ElementTree as ET
import json
import sys
from pathlib import Path
from typing import Dict, List
from datetime import datetime

class Colors:
    HEADER = '\033[95m'
    BLUE = '\033[94m'
    CYAN = '\033[96m'
    GREEN = '\033[92m'
    YELLOW = '\033[93m'
    RED = '\033[91m'
    BOLD = '\033[1m'
    END = '\033[0m'

class ResultsAnalyzer:
    def __init__(self, results_dir: str = "results"):
        self.results_dir = Path(results_dir)
        self.scans = {}
        
    def parse_nmap_xml(self, xml_file: Path) -> Dict:
        """Parse nmap XML output"""
        try:
            tree = ET.parse(xml_file)
            root = tree.getroot()
            
            # Extract host info
            host = root.find('host')
            if host is None:
                return {"error": "No host found in scan"}
            
            # Get host status
            status = host.find('status')
            host_state = status.get('state') if status is not None else 'unknown'
            
            # Get address
            address_elem = host.find('address')
            address = address_elem.get('addr') if address_elem is not None else 'unknown'
            
            # Get ports
            ports = []
            ports_elem = host.find('ports')
            if ports_elem is not None:
                for port in ports_elem.findall('port'):
                    port_id = port.get('portid')
                    protocol = port.get('protocol')
                    
                    state_elem = port.find('state')
                    state = state_elem.get('state') if state_elem is not None else 'unknown'
                    reason = state_elem.get('reason') if state_elem is not None else 'unknown'
                    
                    service_elem = port.find('service')
                    service = service_elem.get('name') if service_elem is not None else 'unknown'
                    
                    ports.append({
                        'port': port_id,
                        'protocol': protocol,
                        'state': state,
                        'reason': reason,
                        'service': service
                    })
            
            return {
                'host': address,
                'state': host_state,
                'ports': ports,
                'total_ports': len(ports)
            }
        except Exception as e:
            return {'error': str(e)}
    
    def load_all_scans(self):
        """Load all XML scan results"""
        xml_files = list(self.results_dir.glob("*.xml"))
        
        if not xml_files:
            print(f"{Colors.RED}❌ No XML files found in {self.results_dir}{Colors.END}")
            return
        
        print(f"{Colors.CYAN}📁 Found {len(xml_files)} scan results{Colors.END}\n")
        
        for xml_file in xml_files:
            # Extract technique name from filename
            # Format: TIMESTAMP_technique.xml
            parts = xml_file.stem.split('_', 1)
            if len(parts) == 2:
                technique = parts[1].replace('_', ' ').title()
            else:
                technique = xml_file.stem
            
            print(f"{Colors.BLUE}⚙️  Parsing: {technique}{Colors.END}")
            result = self.parse_nmap_xml(xml_file)
            self.scans[technique] = result
    
    def compare_port_states(self):
        """Compare port states across different techniques"""
        print(f"\n{Colors.BOLD}{Colors.CYAN}{'='*80}{Colors.END}")
        print(f"{Colors.BOLD}{Colors.CYAN}🔍 PORT STATE COMPARISON{Colors.END}")
        print(f"{Colors.BOLD}{Colors.CYAN}{'='*80}{Colors.END}\n")
        
        # Collect all unique ports
        all_ports = set()
        for scan_data in self.scans.values():
            if 'ports' in scan_data:
                for port in scan_data['ports']:
                    all_ports.add(port['port'])
        
        if not all_ports:
            print(f"{Colors.YELLOW}⚠️  No ports found in scans{Colors.END}")
            return
        
        sorted_ports = sorted(all_ports, key=int)
        
        # Print header
        print(f"{Colors.BOLD}{'Port':<8} {'Service':<15} ", end='')
        for technique in list(self.scans.keys())[:5]:  # Show first 5 techniques
            print(f"{technique[:12]:<13}", end='')
        print(f"{Colors.END}")
        print("─" * 80)
        
        # Print port states for each port
        for port in sorted_ports:
            service = "unknown"
            states = []
            
            for technique, scan_data in self.scans.items():
                if 'ports' in scan_data:
                    port_data = next((p for p in scan_data['ports'] if p['port'] == port), None)
                    if port_data:
                        if service == "unknown":
                            service = port_data['service']
                        state = port_data['state']
                        
                        # Color code states
                        if state == 'open':
                            colored_state = f"{Colors.GREEN}open{Colors.END}"
                        elif state == 'filtered':
                            colored_state = f"{Colors.YELLOW}filtered{Colors.END}"
                        elif state == 'closed':
                            colored_state = f"{Colors.RED}closed{Colors.END}"
                        else:
                            colored_state = state
                        
                        states.append(colored_state)
                    else:
                        states.append(f"{Colors.BLUE}N/A{Colors.END}")
                else:
                    states.append(f"{Colors.BLUE}N/A{Colors.END}")
            
            print(f"{port:<8} {service:<15} ", end='')
            for state in states[:5]:  # Show first 5
                print(f"{state:<22}", end='')  # Account for color codes
            print()
    
    def generate_summary(self):
        """Generate summary statistics"""
        print(f"\n{Colors.BOLD}{Colors.CYAN}{'='*80}{Colors.END}")
        print(f"{Colors.BOLD}{Colors.CYAN}📊 SCAN STATISTICS{Colors.END}")
        print(f"{Colors.BOLD}{Colors.CYAN}{'='*80}{Colors.END}\n")
        
        for technique, scan_data in self.scans.items():
            if 'error' in scan_data:
                print(f"{Colors.RED}❌ {technique}: {scan_data['error']}{Colors.END}")
                continue
            
            ports_by_state = {}
            if 'ports' in scan_data:
                for port in scan_data['ports']:
                    state = port['state']
                    ports_by_state[state] = ports_by_state.get(state, 0) + 1
            
            print(f"{Colors.BOLD}{technique}:{Colors.END}")
            print(f"  Host: {scan_data.get('host', 'unknown')}")
            print(f"  State: {scan_data.get('state', 'unknown')}")
            print(f"  Total Ports: {scan_data.get('total_ports', 0)}")
            print(f"  Port States:")
            for state, count in ports_by_state.items():
                color = Colors.GREEN if state == 'open' else Colors.YELLOW if state == 'filtered' else Colors.RED
                print(f"    {color}{state}: {count}{Colors.END}")
            print()
    
    def find_differences(self):
        """Find techniques that revealed different results"""
        print(f"\n{Colors.BOLD}{Colors.CYAN}{'='*80}{Colors.END}")
        print(f"{Colors.BOLD}{Colors.CYAN}🎯 EVASION EFFECTIVENESS{Colors.END}")
        print(f"{Colors.BOLD}{Colors.CYAN}{'='*80}{Colors.END}\n")
        
        baseline = self.scans.get('Baseline', {})
        if 'ports' not in baseline:
            print(f"{Colors.YELLOW}⚠️  No baseline scan found for comparison{Colors.END}")
            return
        
        baseline_ports = {p['port']: p['state'] for p in baseline['ports']}
        
        print(f"{Colors.BOLD}Comparing all techniques against baseline:{Colors.END}\n")
        
        for technique, scan_data in self.scans.items():
            if technique == 'Baseline' or 'ports' not in scan_data:
                continue
            
            scan_ports = {p['port']: p['state'] for p in scan_data['ports']}
            
            # Find differences
            differences = []
            for port, state in scan_ports.items():
                baseline_state = baseline_ports.get(port, 'not_scanned')
                if state != baseline_state:
                    differences.append({
                        'port': port,
                        'baseline': baseline_state,
                        'technique': state
                    })
            
            if differences:
                print(f"{Colors.GREEN}✅ {technique} - Found {len(differences)} differences:{Colors.END}")
                for diff in differences:
                    print(f"   Port {diff['port']}: {diff['baseline']} → {diff['technique']}")
            else:
                print(f"{Colors.BLUE}ℹ️  {technique} - Same as baseline{Colors.END}")
    
    def export_html_report(self, output_file: str = "report.html"):
        """Export results to HTML"""
        html_content = f"""
<!DOCTYPE html>
<html>
<head>
    <title>EvasionIPS Scan Report</title>
    <style>
        body {{
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: #333;
            padding: 20px;
        }}
        .container {{
            max-width: 1200px;
            margin: 0 auto;
            background: white;
            padding: 30px;
            border-radius: 10px;
            box-shadow: 0 10px 40px rgba(0,0,0,0.3);
        }}
        h1 {{
            color: #667eea;
            border-bottom: 3px solid #667eea;
            padding-bottom: 10px;
        }}
        h2 {{
            color: #764ba2;
            margin-top: 30px;
        }}
        table {{
            width: 100%;
            border-collapse: collapse;
            margin: 20px 0;
        }}
        th {{
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            padding: 12px;
            text-align: left;
        }}
        td {{
            padding: 10px;
            border-bottom: 1px solid #ddd;
        }}
        tr:hover {{
            background-color: #f5f5f5;
        }}
        .open {{ color: #2ecc71; font-weight: bold; }}
        .filtered {{ color: #f39c12; font-weight: bold; }}
        .closed {{ color: #e74c3c; font-weight: bold; }}
        .timestamp {{
            color: #666;
            font-size: 0.9em;
        }}
    </style>
</head>
<body>
    <div class="container">
        <h1>🔥 EvasionIPS Scan Report</h1>
        <p class="timestamp">Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</p>
        
        <h2>📊 Scan Results</h2>
        <table>
            <tr>
                <th>Technique</th>
                <th>Host State</th>
                <th>Ports Discovered</th>
                <th>Open</th>
                <th>Filtered</th>
                <th>Closed</th>
            </tr>
"""
        
        for technique, scan_data in self.scans.items():
            if 'error' in scan_data:
                continue
            
            ports_by_state = {}
            if 'ports' in scan_data:
                for port in scan_data['ports']:
                    state = port['state']
                    ports_by_state[state] = ports_by_state.get(state, 0) + 1
            
            html_content += f"""
            <tr>
                <td><strong>{technique}</strong></td>
                <td>{scan_data.get('state', 'unknown')}</td>
                <td>{scan_data.get('total_ports', 0)}</td>
                <td class="open">{ports_by_state.get('open', 0)}</td>
                <td class="filtered">{ports_by_state.get('filtered', 0)}</td>
                <td class="closed">{ports_by_state.get('closed', 0)}</td>
            </tr>
"""
        
        html_content += """
        </table>
    </div>
</body>
</html>
"""
        
        output_path = self.results_dir / output_file
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(html_content)
        
        print(f"\n{Colors.GREEN}✅ HTML report exported: {output_path}{Colors.END}")
    
    def run_analysis(self):
        """Run full analysis"""
        print(f"""
{Colors.CYAN}╔═══════════════════════════════════════════════════════════════╗
║                                                               ║
║            🔬 EvasionIPS Results Analyzer 🔬                  ║
║                                                               ║
╚═══════════════════════════════════════════════════════════════╝{Colors.END}
""")
        
        self.load_all_scans()
        
        if not self.scans:
            print(f"{Colors.RED}❌ No scans loaded{Colors.END}")
            return
        
        self.generate_summary()
        self.compare_port_states()
        self.find_differences()
        self.export_html_report()
        
        print(f"\n{Colors.GREEN}{Colors.BOLD}✨ Analysis complete!{Colors.END}\n")


def main():
    import argparse
    
    parser = argparse.ArgumentParser(description="Analyze EvasionIPS scan results")
    parser.add_argument('-d', '--directory', default='results', help='Results directory')
    parser.add_argument('-o', '--output', default='report.html', help='HTML report filename')
    
    args = parser.parse_args()
    
    analyzer = ResultsAnalyzer(args.directory)
    analyzer.run_analysis()


if __name__ == "__main__":
    main()
