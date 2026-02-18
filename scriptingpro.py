#!/usr/bin/env python3
"""
Scripting Pro - Framework Profesional de Pentesting
CLI Principal para ejecutar reconocimiento, escaneo y reportes

Uso:
    python scriptingpro.py reconocer -d ejemplo.com
    python scriptingpro.py escanear xss -i urls.txt
    python scriptingpro.py reportar -i hallazgos.json
"""

import sys
import os
import argparse
from pathlib import Path

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent))

from nucleo.utilidades import Logger, ConfigManager, FileManager, banner
from nucleo.reconocimiento import ReconEngine
from escaners.escaner_xss import XSSScanner
from escaners.escaner_sqli import SQLiScanner
from escaners.escaner_idor import IDORScanner


VERSION = "1.0.0"


def cmd_reconocer(args):
    """
    Ejecutar reconocimiento de superficie de ataque
    """
    logger = Logger(verbose=args.verbose)
    config_mgr = ConfigManager()
    
    try:
        config = config_mgr.load_settings()
    except FileNotFoundError:
        logger.warning("Archivo de configuración no encontrado, usando valores por defecto")
        config = {}
    
    # Verificar alcance si está configurado
    try:
        config_mgr.load_scope()
        if not config_mgr.is_in_scope(args.domain):
            logger.error(f"⚠️  ADVERTENCIA: {args.domain} no está en el alcance configurado")
            response = input("¿Continuar de todos modos? (s/n): ")
            if response.lower() != 's':
                logger.info("Operación cancelada")
                return
    except FileNotFoundError:
        logger.warning("No se encontró archivo de alcance (alcance.yaml)")
    
    logger.info(f"Iniciando reconocimiento de {args.domain}")
    
    # Crear motor de reconocimiento
    engine = ReconEngine(args.domain, config)
    
    # Ejecutar reconocimiento
    results = engine.run_full_recon(deep=args.profundo)
    
    # Guardar resultados
    if args.output:
        output_file = args.output
    else:
        output_file = f"salida/reconocimiento/{args.domain}/recon_{args.domain}.json"
    
    FileManager.save_json(output_file, results)
    logger.success(f"Resultados guardados en {output_file}")
    
    # Mostrar resumen
    print("\n" + "="*60)
    print("📊 RESUMEN DE RECONOCIMIENTO")
    print("="*60)
    print(f"Dominio: {args.domain}")
    print(f"Subdominios encontrados: {len(results['subdomains'])}")
    print(f"Hosts activos: {len(results['live_hosts'])}")
    print(f"Hosts escaneados: {len(results['port_scans'])}")
    print("="*60 + "\n")


def cmd_escanear(args):
    """
    Ejecutar escaneo de vulnerabilidades
    """
    logger = Logger(verbose=args.verbose)
    config_mgr = ConfigManager()
    
    try:
        config = config_mgr.load_settings()
    except FileNotFoundError:
        logger.warning("Usando configuración por defecto")
        config = {}
    
    # Cargar targets
    if args.input:
        targets = FileManager.read_lines(args.input)
        logger.info(f"Cargados {len(targets)} targets desde {args.input}")
    else:
        logger.error("Debes especificar un archivo de entrada con -i")
        return
    
    # Determinar qué escáner usar
    scanner_type = args.tipo.lower()
    findings = []
    
    if scanner_type == 'xss':
        logger.info("Iniciando escaneo XSS")
        scanner = XSSScanner(config)
        findings = scanner.scan_multiple(targets)
        
    elif scanner_type == 'sqli':
        logger.info("Iniciando escaneo SQLi")
        scanner = SQLiScanner(config)
        findings = scanner.scan_multiple(targets)
        
    elif scanner_type == 'idor':
        logger.info("Iniciando escaneo IDOR")
        scanner = IDORScanner(config)
        findings = scanner.scan_multiple(targets)
        
    elif scanner_type == 'todos' or scanner_type == 'all':
        logger.info("Iniciando escaneo completo (XSS + SQLi + IDOR)")
        
        # XSS
        logger.info("[1/3] Escaneando XSS...")
        xss_scanner = XSSScanner(config)
        findings.extend(xss_scanner.scan_multiple(targets))
        
        # SQLi
        logger.info("[2/3] Escaneando SQLi...")
        sqli_scanner = SQLiScanner(config)
        findings.extend(sqli_scanner.scan_multiple(targets))
        
        # IDOR
        logger.info("[3/3] Escaneando IDOR...")
        idor_scanner = IDORScanner(config)
        findings.extend(idor_scanner.scan_multiple(targets))
        
    else:
        logger.error(f"Tipo de escáner no válido: {scanner_type}")
        logger.info("Tipos válidos: xss, sqli, idor, todos")
        return
    
    # Guardar resultados
    if args.output:
        output_file = args.output
    else:
        output_file = f"salida/escaneos/scan_{scanner_type}.json"
    
    results = {
        'scanner_type': scanner_type,
        'targets_count': len(targets),
        'findings_count': len(findings),
        'findings': [f.to_dict() for f in findings]
    }
    
    FileManager.save_json(output_file, results)
    logger.success(f"Resultados guardados en {output_file}")
    
    # Mostrar resumen
    print("\n" + "="*60)
    print("🎯 RESUMEN DE ESCANEO")
    print("="*60)
    print(f"Tipo: {scanner_type.upper()}")
    print(f"Targets escaneados: {len(targets)}")
    print(f"Vulnerabilidades encontradas: {len(findings)}")
    
    if findings:
        severity_count = {}
        for f in findings:
            sev = f.severity
            severity_count[sev] = severity_count.get(sev, 0) + 1
        
        print("\nPor severidad:")
        for sev, count in sorted(severity_count.items()):
            print(f"  {sev.upper()}: {count}")
    
    print("="*60 + "\n")


def cmd_reportar(args):
    """
    Generar reporte profesional
    """
    logger = Logger(verbose=args.verbose)
    
    if not args.input:
        logger.error("Debes especificar un archivo de entrada con -i")
        return
    
    # Cargar hallazgos
    try:
        data = FileManager.load_json(args.input)
        findings = data.get('findings', [])
        logger.info(f"Cargados {len(findings)} hallazgos desde {args.input}")
    except Exception as e:
        logger.error(f"Error cargando hallazgos: {str(e)}")
        return
    
    # Generar reporte en formato solicitado
    formato = args.formato.lower()
    
    if formato == 'markdown' or formato == 'md':
        output = args.output if args.output else "salida/reportes/reporte.md"
        generate_markdown_report(findings, output)
        logger.success(f"Reporte Markdown generado: {output}")
        
    elif formato == 'json':
        output = args.output if args.output else "salida/reportes/reporte.json"
        FileManager.save_json(output, {'findings': findings})
        logger.success(f"Reporte JSON generado: {output}")
        
    else:
        logger.error(f"Formato no soportado: {formato}")
        logger.info("Formatos válidos: markdown, json")
        return
    
    print("\n" + "="*60)
    print("📄 REPORTE GENERADO")
    print("="*60)
    print(f"Formato: {formato.upper()}")
    print(f"Archivo: {output}")
    print(f"Hallazgos: {len(findings)}")
    print("="*60 + "\n")


def generate_markdown_report(findings, output_file):
    """
    Generar reporte en formato Markdown
    """
    report = f"""# Reporte de Pentesting - Scripting Pro

**Fecha:** {__import__('time').strftime('%Y-%m-%d %H:%M:%S')}  
**Total de hallazgos:** {len(findings)}

---

## Resumen Ejecutivo

Este reporte contiene los hallazgos de vulnerabilidades descubiertas durante el escaneo automatizado.

### Distribución por Severidad

"""
    
    # Contar por severidad
    severity_count = {}
    for f in findings:
        sev = f.get('severity', 'unknown')
        severity_count[sev] = severity_count.get(sev, 0) + 1
    
    for sev in ['critical', 'high', 'medium', 'low', 'info']:
        count = severity_count.get(sev, 0)
        if count > 0:
            report += f"- **{sev.upper()}**: {count}\n"
    
    report += "\n---\n\n## Hallazgos Detallados\n\n"
    
    # Detalles de cada hallazgo
    for idx, finding in enumerate(findings, 1):
        vuln_type = finding.get('type', 'Unknown')
        url = finding.get('url', 'N/A')
        severity = finding.get('severity', 'unknown').upper()
        description = finding.get('description', 'No description')
        payload = finding.get('payload', 'N/A')
        evidence = finding.get('evidence', 'N/A')
        remediation = finding.get('remediation', 'N/A')
        
        report += f"""### {idx}. {vuln_type} - [{severity}]

**URL:** `{url}`

**Descripción:**  
{description}

**Payload utilizado:**  
```
{payload}
```

**Evidencia:**  
{evidence}

**Remediación:**  
{remediation}

---

"""
    
    # Guardar reporte
    FileManager.write_file(output_file, report)


def cmd_auto(args):
    """
    Ejecutar pipeline completo automático
    """
    logger = Logger(verbose=args.verbose)
    logger.info(f"Iniciando pipeline automático para {args.domain}")
    
    # Step 1: Reconocimiento
    logger.info("FASE 1: Reconocimiento")
    args.output = f"salida/reconocimiento/{args.domain}/auto_recon.json"
    cmd_reconocer(args)
    
    # Step 2: Cargar resultados y escanear
    try:
        recon_data = FileManager.load_json(args.output)
        live_hosts = recon_data.get('live_hosts', [])
        
        if live_hosts:
            logger.info(f"FASE 2: Escaneo de {len(live_hosts)} hosts activos")
            
            # Crear archivo temporal con URLs
            urls_file = f"salida/reconocimiento/{args.domain}/urls_temp.txt"
            urls = [f"https://{host}" for host in live_hosts]
            FileManager.write_lines(urls_file, urls)
            
            # Escanear
            args.tipo = 'todos'
            args.input = urls_file
            args.output = f"salida/escaneos/auto_scan_{args.domain}.json"
            cmd_escanear(args)
            
            # Step 3: Generar reporte
            logger.info("FASE 3: Generación de reporte")
            args.formato = 'markdown'
            args.input = args.output
            args.output = f"salida/reportes/reporte_{args.domain}.md"
            cmd_reportar(args)
            
        else:
            logger.warning("No se encontraron hosts activos para escanear")
            
    except Exception as e:
        logger.error(f"Error en pipeline automático: {str(e)}")
    
    logger.success("Pipeline automático completado")


def main():
    """Main CLI entry point"""
    
    # Mostrar banner
    banner()
    
    # Parser principal
    parser = argparse.ArgumentParser(
        description='Scripting Pro - Framework Profesional de Pentesting',
        formatter_class=argparse.RawDescriptionHelpFormatter
    )
    
    parser.add_argument('--version', action='version', version=f'Scripting Pro {VERSION}')
    parser.add_argument('-v', '--verbose', action='store_true', help='Modo verboso')
    
    # Subcomandos
    subparsers = parser.add_subparsers(dest='comando', help='Comandos disponibles')
    
    # RECONOCER
    parser_recon = subparsers.add_parser('reconocer', help='Ejecutar reconocimiento')
    parser_recon.add_argument('-d', '--domain', required=True, help='Dominio objetivo')
    parser_recon.add_argument('--profundo', action='store_true', help='Escaneo profundo (más lento)')
    parser_recon.add_argument('-o', '--output', help='Archivo de salida (JSON)')
    
    # ESCANEAR
    parser_scan = subparsers.add_parser('escanear', help='Escanear vulnerabilidades')
    parser_scan.add_argument('tipo', choices=['xss', 'sqli', 'idor', 'todos', 'all'], 
                            help='Tipo de escaneo')
    parser_scan.add_argument('-i', '--input', required=True, help='Archivo con lista de URLs')
    parser_scan.add_argument('-o', '--output', help='Archivo de salida (JSON)')
    
    # REPORTAR
    parser_report = subparsers.add_parser('reportar', help='Generar reporte')
    parser_report.add_argument('-i', '--input', required=True, help='Archivo de hallazgos (JSON)')
    parser_report.add_argument('-f', '--formato', default='markdown', 
                              choices=['markdown', 'md', 'json'], help='Formato del reporte')
    parser_report.add_argument('-o', '--output', help='Archivo de salida')
    
    # AUTO
    parser_auto = subparsers.add_parser('auto', help='Pipeline automático completo')
    parser_auto.add_argument('-d', '--domain', required=True, help='Dominio objetivo')
    parser_auto.add_argument('--profundo', action='store_true', help='Escaneo profundo')
    
    # Parse arguments
    args = parser.parse_args()
    
    # Ejecutar comando
    if args.comando == 'reconocer':
        cmd_reconocer(args)
    elif args.comando == 'escanear':
        cmd_escanear(args)
    elif args.comando == 'reportar':
        cmd_reportar(args)
    elif args.comando == 'auto':
        cmd_auto(args)
    else:
        parser.print_help()


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n⚠️  Operación cancelada por el usuario")
        sys.exit(0)
    except Exception as e:
        print(f"\n❌ Error: {str(e)}")
        sys.exit(1)
