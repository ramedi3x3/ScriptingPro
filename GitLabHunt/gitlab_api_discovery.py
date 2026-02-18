"""
🎯 GITLAB API DISCOVERY
Descubre y mapea endpoints de la API de GitLab
"""
import sys, io, requests, json, time
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

class GitLabAPIDiscovery:
    def __init__(self):
        self.base_url = 'https://gitlab.com/api/v4'
        self.graphql_url = 'https://gitlab.com/api/graphql'
        self.findings = []
        self.results_file = 'GitLabHunt/gitlab_api_endpoints.json'
        
    def banner(self):
        print("="*70)
        print("🎯 GITLAB API DISCOVERY")
        print("="*70)
        print(f"Target: {self.base_url}")
        print("="*70)
        
    def test_version(self):
        """Test version endpoint"""
        print("\n[1/5] Testing version endpoint...")
        
        try:
            r = requests.get(f"{self.base_url}/version", timeout=10)
            if r.status_code == 200:
                data = r.json()
                print(f"   ✅ GitLab Version: {data.get('version', 'N/A')}")
                print(f"   ✅ Revision: {data.get('revision', 'N/A')[:8]}")
                self.findings.append({
                    'endpoint': '/version',
                    'status': 200,
                    'finding': 'Version disclosure',
                    'data': data
                })
        except Exception as e:
            print(f"   ⚠️ Error: {e}")
    
    def test_common_endpoints(self):
        """Test common API endpoints"""
        print("\n[2/5] Testing common endpoints...")
        
        endpoints = [
            '/projects',
            '/users',
            '/groups',
            '/issues',
            '/merge_requests',
            '/snippets',
            '/namespaces',
            '/search',
            '/runners',
            '/deploy_keys'
        ]
        
        for endpoint in endpoints:
            try:
                r = requests.get(f"{self.base_url}{endpoint}", timeout=5)
                status = r.status_code
                
                if status == 200:
                    print(f"   ✅ {endpoint} - 200 OK")
                    self.findings.append({
                        'endpoint': endpoint,
                        'status': 200,
                        'note': 'Publicly accessible'
                    })
                elif status == 401:
                    print(f"   🔒 {endpoint} - 401 (Auth required)")
                elif status == 403:
                    print(f"   🚫 {endpoint} - 403 (Forbidden)")
                else:
                    print(f"   ℹ️  {endpoint} - {status}")
                    
                time.sleep(0.2)  # Rate limit friendly
            except:
                pass
    
    def test_graphql(self):
        """Test GraphQL endpoint"""
        print("\n[3/5] Testing GraphQL...")
        
        # Simple introspection query
        query = {
            "query": "{ __schema { types { name } } }"
        }
        
        try:
            r = requests.post(
                self.graphql_url,
                json=query,
                headers={'Content-Type': 'application/json'},
                timeout=10
            )
            
            if r.status_code == 200:
                data = r.json()
                
                if 'data' in data and '__schema' in data.get('data', {}):
                    types = data['data']['__schema']['types']
                    print(f"   🚨 GraphQL INTROSPECTION ENABLED!")
                    print(f"   🎯 {len(types)} types discovered")
                    print(f"   🔍 First 5 types:")
                    for t in types[:5]:
                        print(f"      → {t['name']}")
                    
                    self.findings.append({
                        'endpoint': '/api/graphql',
                        'status': 200,
                        'finding': 'GraphQL introspection enabled',
                        'severity': 'MEDIUM',
                        'types_count': len(types)
                    })
                else:
                    print(f"   ✅ GraphQL responds but introspection disabled")
            else:
                print(f"   Status: {r.status_code}")
        except Exception as e:
            print(f"   ⚠️ Error: {e}")
    
    def test_authentication_endpoints(self):
        """Test authentication-related endpoints"""
        print("\n[4/5] Testing authentication endpoints...")
        
        auth_endpoints = [
            '/oauth/token',
            '/oauth/authorize',
            '/session',
            '/users/sign_in',
            '/users/sign_out',
            '/users/password'
        ]
        
        for endpoint in auth_endpoints:
            try:
                r = requests.get(f"https://gitlab.com{endpoint}", timeout=5, allow_redirects=False)
                print(f"   ℹ️  {endpoint} - {r.status_code}")
                time.sleep(0.2)
            except:
                pass
    
    def save_results(self):
        """Save findings"""
        print("\n[5/5] Saving results...")
        
        results = {
            'target': 'gitlab.com',
            'timestamp': time.strftime('%Y-%m-%d %H:%M:%S'),
            'findings_count': len(self.findings),
            'findings': self.findings
        }
        
        with open(self.results_file, 'w', encoding='utf-8') as f:
            json.dump(results, f, indent=2)
        
        print(f"   💾 Saved: {self.results_file}")
    
    def display_summary(self):
        """Display summary"""
        print("\n" + "="*70)
        print("📊 DISCOVERY SUMMARY")
        print("="*70)
        
        print(f"\n✅ Total findings: {len(self.findings)}\n")
        
        # Group by severity
        high_value = [f for f in self.findings if f.get('severity') == 'MEDIUM' or f.get('finding')]
        
        if high_value:
            print("🔥 HIGH-VALUE FINDINGS:")
            for finding in high_value:
                print(f"   → {finding.get('endpoint')}: {finding.get('finding', 'N/A')}")
        
        print("\n💡 NEXT STEPS:")
        print("   1. Test GraphQL queries for info disclosure")
        print("   2. Enumerate public projects/users")
        print("   3. Test API parameter fuzzing")
        print("   4. Check for IDOR in endpoints")
    
    def run(self):
        """Run full discovery"""
        self.banner()
        self.test_version()
        self.test_common_endpoints()
        self.test_graphql()
        self.test_authentication_endpoints()
        self.save_results()
        self.display_summary()
        
        print("\n✅ API discovery complete!")
        return self.findings


if __name__ == "__main__":
    disco = GitLabAPIDiscovery()
    disco.run()
