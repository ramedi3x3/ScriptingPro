"""
🔍 GITLAB SUBDOMAIN HUNTER
Enumera subdominios de gitlab.com con técnicas agresivas
"""
import sys, io, subprocess, time, json
import threading
from concurrent.futures import ThreadPoolExecutor
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

class SubdomainHunter:
    def __init__(self, target='gitlab.com'):
        self.target = target
        self.found_subdomains = set()
        self.results_file = 'GitLabHunt/gitlab_subdomains.json'
        
    def banner(self):
        print("="*70)
        print(f"🔍 SUBDOMAIN HUNTER - {self.target}")
        print("="*70)
        
    def common_subdomains(self):
        """Probar subdominios comunes"""
        print("\n[1/4] Testing common subdomains...")
        
        common = [
            'www', 'api', 'app', 'auth', 'admin', 'dev', 'staging', 
            'test', 'qa', 'prod', 'dashboard', 'portal', 'docs', 
            'support', 'help', 'blog', 'about', 'status', 'monitor',
            'gitlab', 'git', 'registry', 'pages', 'backend', 'frontend',
            'customers', 'accounts', 'login', 'sso', 'oauth', 'secure',
            'upload', 'download', 'cdn', 'static', 'assets', 'media'
        ]
        
        def check_subdomain(sub):
            domain = f"{sub}.{self.target}"
            try:
                result = subprocess.run(
                    ['nslookup', domain],
                    capture_output=True,
                    text=True,
                    timeout=3
                )
                
                if 'Name:' in result.stdout and 'Address' in result.stdout:
                    self.found_subdomains.add(domain)
                    print(f"   ✅ {domain}")
                    return domain
            except:
                pass
            return None
        
        with ThreadPoolExecutor(max_workers=10) as executor:
            executor.map(check_subdomain, common)
        
        print(f"\n   Found: {len(self.found_subdomains)} subdomains")
    
    def dns_enumeration(self):
        """DNS enumeration con nslookup"""
        print("\n[2/4] DNS record enumeration...")
        
        try:
            # ANY records
            result = subprocess.run(
                ['nslookup', '-type=ANY', self.target],
                capture_output=True,
                text=True,
                timeout=5
            )
            
            if result.stdout:
                print("   DNS Records found:")
                lines = result.stdout.split('\n')
                for line in lines[2:10]:  # Primeras líneas relevantes
                    if line.strip():
                        print(f"      {line.strip()}")
        except Exception as e:
            print(f"   ⚠️ DNS enum error: {e}")
    
    def known_gitlab_subdomains(self):
        """Subdominios conocidos específicos de GitLab"""
        print("\n[3/4] Testing known GitLab-specific subdomains...")
        
        gitlab_specific = [
            'about', 'docs', 'forum', 'customers', 'page', 'registry',
            'mattermost', 'ci', 'runner', 'monitor', 'prometheus', 
            'grafana', 'sentry', 'alerts', 'logger', 'trace'
        ]
        
        for sub in gitlab_specific:
            domain = f"{sub}.{self.target}"
            try:
                result = subprocess.run(
                    ['nslookup', domain],
                    capture_output=True,
                    text=True,
                    timeout=3
                )
                
                if 'Name:' in result.stdout:
                    self.found_subdomains.add(domain)
                    print(f"   ✅ {domain}")
            except:
                pass
    
    def save_results(self):
        """Guardar resultados"""
        print("\n[4/4] Saving results...")
        
        results = {
            'target': self.target,
            'total_found': len(self.found_subdomains),
            'subdomains': sorted(list(self.found_subdomains)),
            'timestamp': time.strftime('%Y-%m-%d %H:%M:%S')
        }
        
        with open(self.results_file, 'w', encoding='utf-8') as f:
            json.dump(results, f, indent=2)
        
        print(f"   💾 Saved: {self.results_file}")
    
    def display_results(self):
        """Mostrar resumen"""
        print("\n" + "="*70)
        print("📊 RESULTS")
        print("="*70)
        
        print(f"\n✅ Total subdomains found: {len(self.found_subdomains)}\n")
        
        for subdomain in sorted(self.found_subdomains):
            print(f"   🎯 {subdomain}")
        
        print("\n" + "="*70)
        print("🎯 HIGH-VALUE TARGETS")
        print("="*70)
        
        high_value = []
        keywords = ['api', 'auth', 'admin', 'dashboard', 'backend', 'upload', 'registry']
        
        for sub in self.found_subdomains:
            if any(kw in sub for kw in keywords):
                high_value.append(sub)
        
        if high_value:
            print("\n🔥 Priority targets for testing:")
            for target in high_value:
                print(f"   → {target}")
        else:
            print("\n   All targets are equal priority")
    
    def run(self):
        """Ejecutar hunting completo"""
        self.banner()
        self.common_subdomains()
        self.dns_enumeration()
        self.known_gitlab_subdomains()
        self.save_results()
        self.display_results()
        
        print("\n✅ Subdomain hunting complete!")
        return list(self.found_subdomains)


if __name__ == "__main__":
    hunter = SubdomainHunter('gitlab.com')
    hunter.run()
