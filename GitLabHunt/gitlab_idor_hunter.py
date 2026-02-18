"""
🎯 GITLAB IDOR HUNTER
Tests for Insecure Direct Object References in projects/groups
"""
import sys, io, requests, json, time
from concurrent.futures import ThreadPoolExecutor
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

class GitLabIDORHunter:
    def __init__(self):
        self.base_url = 'https://gitlab.com/api/v4'
        self.findings = []
        self.accessible_projects = []
        
    def banner(self):
        print("="*70)
        print("🎯 GITLAB IDOR HUNTER")
        print("="*70)
        print("Testing: Project & Group Access Control")
        print("="*70)
        
    def test_project_enum(self):
        """Enumerate accessible projects"""
        print("\n[1/3] Enumerating public projects...")
        
        project_ids = range(1, 50)  # Test first 50 IDs
        
        def test_project(pid):
            try:
                r = requests.get(
                    f"{self.base_url}/projects/{pid}",
                    timeout=5
                )
                
                if r.status_code == 200:
                    data = r.json()
                    self.accessible_projects.append({
                        'id': pid,
                        'name': data.get('name'),
                        'path': data.get('path_with_namespace'),
                        'visibility': data.get('visibility')
                    })
                    print(f"   ✅ Project {pid}: {data.get('path_with_namespace')} ({data.get('visibility')})")
                    return data
                
                time.sleep(0.1)  # Rate limiting
            except:
                pass
            return None
        
        with ThreadPoolExecutor(max_workers=5) as executor:
            executor.map(test_project, project_ids)
        
        print(f"\n   Found: {len(self.accessible_projects)} accessible projects")
        
        if self.accessible_projects:
            self.findings.append({
                'finding': 'Public projects enumerable',
                'severity': 'INFO',
                'count': len(self.accessible_projects),
                'note': 'This is expected behavior, not a vulnerability'
            })
    
    def test_group_enum(self):
        """Enumerate groups"""
        print("\n[2/3] Testing group enumeration...")
        
        try:
            r = requests.get(
                f"{self.base_url}/groups",
                params={'per_page': 10},
                timeout=10
            )
            
            if r.status_code == 200:
                groups = r.json()
                print(f"   ✅ {len(groups)} groups accessible")
                
                for group in groups[:5]:
                    print(f"      → {group.get('full_path')}")
            elif r.status_code == 403:
                print("   🔒 Groups enumeration forbidden")
        except Exception as e:
            print(f"   ⚠️ Error: {e}")
    
    def test_idor_patterns(self):
        """Test IDOR patterns in endpoints"""
        print("\n[3/3] Testing IDOR patterns...")
        
        if not self.accessible_projects:
            print("   ℹ️  No projects to test IDOR")
            return
        
        # Get first accessible project
        test_project = self.accessible_projects[0]
        pid = test_project['id']
        
        print(f"\n   Using project {pid} for testing...")
        
        # Test different endpoints
        endpoints_to_test = [
            f"/projects/{pid}/issues",
            f"/projects/{pid}/merge_requests",
            f"/projects/{pid}/pipelines",
            f"/projects/{pid}/members",
            f"/projects/{pid}/variables",  # Should be private!
            f"/projects/{pid}/hooks"  # Should be private!
        ]
        
        for endpoint in endpoints_to_test:
            try:
                r = requests.get(f"{self.base_url}{endpoint}", timeout=5)
                
                if r.status_code == 200:
                    data = r.json()
                    if isinstance(data, list):
                        print(f"   ✅ {endpoint}: {len(data)} items (public)")
                    else:
                        print(f"   ✅ {endpoint}: accessible")
                        
                    # Check for sensitive data
                    if 'variables' in endpoint or 'hooks' in endpoint:
                        self.findings.append({
                            'finding': f'Sensitive endpoint accessible: {endpoint}',
                            'severity': 'HIGH',
                            'project_id': pid
                        })
                        print(f"      🚨 SENSITIVE DATA EXPOSED!")
                        
                elif r.status_code == 401:
                    print(f"   🔒 {endpoint}: Auth required")
                elif r.status_code == 403:
                    print(f"   🚫 {endpoint}: Forbidden")
                else:
                    print(f"   ℹ️  {endpoint}: {r.status_code}")
                
                time.sleep(0.2)
            except:
                pass
    
    def generate_report(self):
        """Generate report"""
        print("\n" + "="*70)
        print("📊 IDOR TESTING REPORT")
        print("="*70)
        
        print(f"\n✅ Total findings: {len(self.findings)}\n")
        
        if self.findings:
            high_severity = [f for f in self.findings if f.get('severity') == 'HIGH']
            
            if high_severity:
                print("🚨 HIGH SEVERITY FINDINGS:")
                for finding in high_severity:
                    print(f"   → {finding.get('finding')}")
        
        # Save
        report = {
            'target': 'gitlab.com',
            'test_type': 'IDOR',
            'accessible_projects': self.accessible_projects,
            'findings': self.findings
        }
        
        with open('GitLabHunt/idor_test_report.json', 'w') as f:
            json.dump(report, f, indent=2)
        
        print(f"\n💾 Report saved: idor_test_report.json")
        
        print("\n" + "="*70)
        print("✅ IDOR TESTING COMPLETE")
        print("="*70)
        
        if not any(f.get('severity') == 'HIGH' for f in self.findings):
            print("\nℹ️  No critical IDOR vulnerabilities found")
            print("   This is expected - GitLab has good access controls")
        
    def run(self):
        """Run full IDOR testing"""
        self.banner()
        self.test_project_enum()
        self.test_group_enum()
        self.test_idor_patterns()
        self.generate_report()
        return self.findings


if __name__ == "__main__":
    hunter = GitLabIDORHunter()
    hunter.run()
