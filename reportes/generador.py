"""
Scripting Pro - Generador de Reportes
Sistema para generar reportes profesionales de hallazgos
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from typing import List, Dict
import time

from nucleo.utilidades import FileManager, Logger


class ReportGenerator:
    """
    Generador de reportes profesionales
    """
    
    def __init__(self, findings: List[Dict], config: Dict = None):
        """
        Initialize report generator
        
        Args:
            findings: List of findings dictionaries
            config: Configuration dictionary
        """
        self.findings = findings
        self.config = config or {}
        self.logger = Logger(verbose=self.config.get('verbose', False))
    
    def generate_markdown(self, output_file: str):
        """
        Generate markdown report
        
        Args:
            output_file: Output file path
        """
        report = self._build_markdown_report()
        FileManager.write_file(output_file, report)
        self.logger.success(f"Reporte Markdown generado: {output_file}")
    
    def generate_html(self, output_file: str):
        """
        Generate HTML report
        
        Args:
            output_file: Output file path
        """
        markdown_content = self._build_markdown_report()
        
        # Convertir markdown a HTML básico
        html = f"""<!DOCTYPE html>
<html lang="es">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Reporte de Pentesting - Scripting Pro</title>
    <style>
        body {{
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Oxygen, Ubuntu, Cantarell, sans-serif;
            line-height: 1.6;
            max-width: 1200px;
            margin: 0 auto;
            padding: 20px;
            background: #f5f5f5;
        }}
        .container {{
            background: white;
            padding: 40px;
            border-radius: 8px;
            box-shadow: 0 2px 10px rgba(0,0,0,0.1);
        }}
        h1 {{
            color: #2c3e50;
            border-bottom: 3px solid #3498db;
            padding-bottom: 10px;
        }}
        h2 {{
            color: #34495e;
            margin-top: 30px;
        }}
        h3 {{
            color: #7f8c8d;
        }}
        .critical {{ background: #e74c3c; color: white; padding: 5px 10px; border-radius: 3px; }}
        .high {{ background: #e67e22; color: white; padding: 5px 10px; border-radius: 3px; }}
        .medium {{ background: #f39c12; color: white; padding: 5px 10px; border-radius: 3px; }}
        .low {{ background: #27ae60; color: white; padding: 5px 10px; border-radius: 3px; }}
        .info {{ background: #3498db; color: white; padding: 5px 10px; border-radius: 3px; }}
        code {{
            background: #ecf0f1;
            padding: 2px 6px;
            border-radius: 3px;
            font-family: 'Courier New', monospace;
        }}
        pre {{
            background: #2c3e50;
            color: #ecf0f1;
            padding: 15px;
            border-radius: 5px;
            overflow-x: auto;
        }}
        .finding {{
            border: 1px solid #ddd;
            padding: 20px;
            margin: 20px 0;
            border-radius: 5px;
            background: #fafafa;
        }}
    </style>
</head>
<body>
    <div class="container">
        <h1>🎯 Reporte de Pentesting - Scripting Pro</h1>
        <p><strong>Fecha:</strong> {time.strftime('%Y-%m-%d %H:%M:%S')}</p>
        <p><strong>Total de hallazgos:</strong> {len(self.findings)}</p>
        
        <h2>📊 Resumen Ejecutivo</h2>
        {self._generate_html_summary()}
        
        <h2>🔍 Hallazgos Detallados</h2>
        {self._generate_html_findings()}
    </div>
</body>
</html>"""
        
        FileManager.write_file(output_file, html)
        self.logger.success(f"Reporte HTML generado: {output_file}")
    
    def generate_hackerone_template(self, finding_index: int = 0) -> str:
        """
        Generate HackerOne submission template for a specific finding
        
        Args:
            finding_index: Index of finding to generate template for
            
        Returns:
            HackerOne formatted report
        """
        if finding_index >= len(self.findings):
            return "Invalid finding index"
        
        finding = self.findings[finding_index]
        
        template = f"""## Summary

{finding.get('description', 'Vulnerability found')}

## Steps To Reproduce

1. Navigate to: `{finding.get('url', 'N/A')}`
2. Inject payload: `{finding.get('payload', 'N/A')}`
3. Observe the vulnerability

## Impact

{finding.get('evidence', 'Security vulnerability detected')}

This vulnerability could allow an attacker to:
- {self._get_impact_description(finding.get('type', 'Unknown'))}

## Remediation

{finding.get('remediation', 'Implement proper input validation and output encoding')}

## Supporting Material/References

- Vulnerability Type: {finding.get('type', 'Unknown')}
- Severity: {finding.get('severity', 'medium').upper()}
- CVSS Score: {finding.get('cvss_score', 'N/A')}

## System Information

- Scanner: Scripting Pro v1.0
- Detection Date: {finding.get('timestamp', 'N/A')}
"""
        
        return template
    
    def _build_markdown_report(self) -> str:
        """Build complete markdown report"""
        report = f"""# 🎯 Reporte de Pentesting - Scripting Pro

**Fecha:** {time.strftime('%Y-%m-%d %H:%M:%S')}  
**Total de hallazgos:** {len(self.findings)}

---

## 📊 Resumen Ejecutivo

Este reporte contiene los hallazgos de vulnerabilidades descubiertas durante el escaneo automatizado con Scripting Pro.

### Distribución por Severidad

"""
        
        # Contar por severidad
        severity_count = self._count_by_severity()
        
        for sev in ['critical', 'high', 'medium', 'low', 'info']:
            count = severity_count.get(sev, 0)
            if count > 0:
                emoji = self._get_severity_emoji(sev)
                report += f"- {emoji} **{sev.upper()}**: {count}\n"
        
        report += "\n### Distribución por Tipo\n\n"
        
        type_count = self._count_by_type()
        for vuln_type, count in sorted(type_count.items(), key=lambda x: x[1], reverse=True):
            report += f"- **{vuln_type}**: {count}\n"
        
        report += "\n---\n\n## 🔍 Hallazgos Detallados\n\n"
        
        # Ordenar por severidad
        sorted_findings = sorted(
            self.findings, 
            key=lambda x: self._severity_to_number(x.get('severity', 'info')),
            reverse=True
        )
        
        # Detalles de cada hallazgo
        for idx, finding in enumerate(sorted_findings, 1):
            vuln_type = finding.get('type', 'Unknown')
            url = finding.get('url', 'N/A')
            severity = finding.get('severity', 'unknown').upper()
            description = finding.get('description', 'No description')
            payload = finding.get('payload', 'N/A')
            evidence = finding.get('evidence', 'N/A')
            remediation = finding.get('remediation', 'N/A')
            cvss = finding.get('cvss_score', 'N/A')
            
            emoji = self._get_severity_emoji(severity.lower())
            
            report += f"""### {idx}. {vuln_type}

{emoji} **Severidad:** {severity} | **CVSS:** {cvss}

**URL Afectada:**  
```
{url}
```

**Descripción:**  
{description}

**Payload Utilizado:**  
```
{payload}
```

**Evidencia:**  
{evidence}

**Recomendación de Remediación:**  
{remediation}

**Timestamp:** {finding.get('timestamp', 'N/A')}

---

"""
        
        # Agregar recomendaciones generales
        report += self._add_general_recommendations()
        
        return report
    
    def _generate_html_summary(self) -> str:
        """Generate HTML summary section"""
        severity_count = self._count_by_severity()
        
        html = "<ul>"
        for sev in ['critical', 'high', 'medium', 'low', 'info']:
            count = severity_count.get(sev, 0)
            if count > 0:
                html += f'<li><span class="{sev}">{sev.upper()}</span>: {count}</li>'
        html += "</ul>"
        
        return html
    
    def _generate_html_findings(self) -> str:
        """Generate HTML findings section"""
        html = ""
        
        sorted_findings = sorted(
            self.findings,
            key=lambda x: self._severity_to_number(x.get('severity', 'info')),
            reverse=True
        )
        
        for idx, finding in enumerate(sorted_findings, 1):
            severity = finding.get('severity', 'unknown').lower()
            html += f"""
            <div class="finding">
                <h3>{idx}. {finding.get('type', 'Unknown')}</h3>
                <p><span class="{severity}">{severity.upper()}</span> | CVSS: {finding.get('cvss_score', 'N/A')}</p>
                <p><strong>URL:</strong> <code>{finding.get('url', 'N/A')}</code></p>
                <p><strong>Descripción:</strong> {finding.get('description', 'N/A')}</p>
                <p><strong>Payload:</strong></p>
                <pre>{finding.get('payload', 'N/A')}</pre>
                <p><strong>Evidencia:</strong> {finding.get('evidence', 'N/A')}</p>
                <p><strong>Remediación:</strong> {finding.get('remediation', 'N/A')}</p>
            </div>
            """
        
        return html
    
    def _count_by_severity(self) -> Dict[str, int]:
        """Count findings by severity"""
        severity_count = {}
        for f in self.findings:
            sev = f.get('severity', 'unknown').lower()
            severity_count[sev] = severity_count.get(sev, 0) + 1
        return severity_count
    
    def _count_by_type(self) -> Dict[str, int]:
        """Count findings by type"""
        type_count = {}
        for f in self.findings:
            vuln_type = f.get('type', 'Unknown')
            type_count[vuln_type] = type_count.get(vuln_type, 0) + 1
        return type_count
    
    def _severity_to_number(self, severity: str) -> int:
        """Convert severity to number for sorting"""
        severity_map = {
            'critical': 5,
            'high': 4,
            'medium': 3,
            'low': 2,
            'info': 1
        }
        return severity_map.get(severity.lower(), 0)
    
    def _get_severity_emoji(self, severity: str) -> str:
        """Get emoji for severity"""
        emoji_map = {
            'critical': '🔴',
            'high': '🟠',
            'medium': '🟡',
            'low': '🟢',
            'info': '🔵'
        }
        return emoji_map.get(severity.lower(), '⚪')
    
    def _get_impact_description(self, vuln_type: str) -> str:
        """Get impact description for vulnerability type"""
        impact_map = {
            'XSS': 'Execute arbitrary JavaScript in victim browsers, steal session cookies, perform phishing attacks',
            'SQL Injection': 'Extract sensitive database information, modify data, or gain unauthorized access',
            'IDOR': 'Access unauthorized resources belonging to other users, breach confidentiality'
        }
        
        for key in impact_map:
            if key.lower() in vuln_type.lower():
                return impact_map[key]
        
        return 'Compromise system security and data integrity'
    
    def _add_general_recommendations(self) -> str:
        """Add general security recommendations"""
        return """
## 🛡️ Recomendaciones Generales

### Mejores Prácticas de Seguridad

1. **Validación de Entrada**
   - Validar y sanitizar toda entrada de usuario
   - Usar listas blancas en lugar de listas negras
   - Implementar validación tanto en cliente como en servidor

2. **Autenticación y Autorización**
   - Implementar control de acceso robusto
   - Verificar permisos en cada request
   - Usar referencias indirectas a objetos

3. **Configuración de Seguridad**
   - Implementar Content-Security-Policy headers
   - Usar HTTPS en todas las comunicaciones
   - Mantener componentes actualizados

4. **Monitoreo y Logging**
   - Implementar logging de eventos de seguridad
   - Monitorear intentos de ataque
   - Establecer alertas automáticas

---

**Generado por Scripting Pro v1.0**  
*Framework Profesional de Pentesting*
"""


if __name__ == "__main__":
    # Test
    test_findings = [
        {
            'type': 'XSS',
            'url': 'https://example.com/search?q=test',
            'severity': 'high',
            'description': 'XSS vulnerability found',
            'payload': '<script>alert(1)</script>',
            'evidence': 'Payload reflected',
            'remediation': 'Encode output',
            'cvss_score': 7.4,
            'timestamp': time.strftime('%Y-%m-%d %H:%M:%S')
        }
    ]
    
    generator = ReportGenerator(test_findings)
    generator.generate_markdown('test_report.md')
    print("Test report generated")
